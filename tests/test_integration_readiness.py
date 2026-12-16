"""Tests for the CEUNIA Ω integration readiness kernel."""
import unittest
from datetime import datetime, timezone

from core.integrations.readiness import (
    IntegrationDomain, IntegrationRegistry, IntegrationSpec,
    ReadinessStatus, HealthcheckEvidence, make_event_envelope,
)


class IntegrationReadinessTests(unittest.TestCase):
    def setUp(self):
        self.registry = IntegrationRegistry()

    def test_catalogue_is_inventory_not_automatic_connection(self):
        self.assertIn("openai", self.registry.providers())
        result = self.registry.assess(
            "openai", IntegrationDomain.CEUNIA_PLATFORM, environ={}
        )
        self.assertEqual(result.status, ReadinessStatus.NOT_CONFIGURED.value)
        self.assertFalse(result.network_check_performed)

    def test_secret_values_are_never_returned(self):
        result = self.registry.assess(
            "openai", IntegrationDomain.CEUNIA_PLATFORM,
            environ={"OPENAI_API_KEY": "DO_NOT_ECHO"},
        )
        self.assertEqual(result.status, ReadinessStatus.CREDENTIALS_PRESENT.value)
        self.assertNotIn("DO_NOT_ECHO", repr(result))
        self.assertFalse(result.secret_values_exposed)

    def test_domains_are_isolated(self):
        with self.assertRaises(PermissionError):
            self.registry.assess("mercado_pago", IntegrationDomain.CEUNIA_PLATFORM, environ={})

    def test_scopes_and_healthcheck_required_for_verified_status(self):
        result = self.registry.assess(
            "openai", IntegrationDomain.CEUNIA_PLATFORM,
            environ={"OPENAI_API_KEY": "placeholder"},
            authorized_scopes=("responses.create",),
        )
        self.assertEqual(result.status, ReadinessStatus.AUTHORIZED_UNVERIFIED.value)
        verified = self.registry.assess(
            "openai", IntegrationDomain.CEUNIA_PLATFORM,
            environ={"OPENAI_API_KEY": "placeholder"},
            authorized_scopes=("responses.create",), healthcheck_evidence=HealthcheckEvidence(
                provider="openai", domain=IntegrationDomain.CEUNIA_PLATFORM,
                verifier="openai-adapter-v1", evidence_ref="audit://healthchecks/001",
                checked_at=datetime(2026, 12, 15, tzinfo=timezone.utc),
                expires_at=datetime(2027, 1, 15, tzinfo=timezone.utc),
            ),
        )
        self.assertEqual(verified.status, ReadinessStatus.HEALTHCHECK_PASSED.value)

    def test_healthcheck_boolean_without_evidence_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "healthcheck_evidence_required"):
            self.registry.assess(
                "openai", IntegrationDomain.CEUNIA_PLATFORM,
                environ={"OPENAI_API_KEY": "placeholder"},
                authorized_scopes=("responses.create",), healthcheck_passed=True,
            )

    def test_healthcheck_evidence_for_wrong_provider_is_rejected(self):
        evidence = HealthcheckEvidence(
            provider="github", domain=IntegrationDomain.CEUNIA_PLATFORM,
            verifier="adapter", evidence_ref="audit://wrong",
            checked_at=datetime(2026, 12, 15, tzinfo=timezone.utc),
            expires_at=datetime(2027, 1, 15, tzinfo=timezone.utc),
        )
        with self.assertRaisesRegex(ValueError, "healthcheck_evidence_subject_mismatch"):
            self.registry.assess(
                "openai", IntegrationDomain.CEUNIA_PLATFORM,
                environ={"OPENAI_API_KEY": "placeholder"},
                authorized_scopes=("responses.create",), healthcheck_evidence=evidence,
            )

    def test_expired_healthcheck_evidence_is_rejected(self):
        evidence = HealthcheckEvidence(
            provider="openai", domain=IntegrationDomain.CEUNIA_PLATFORM,
            verifier="adapter", evidence_ref="audit://expired",
            checked_at=datetime(2020, 1, 1, tzinfo=timezone.utc),
            expires_at=datetime(2020, 1, 2, tzinfo=timezone.utc),
        )
        with self.assertRaisesRegex(ValueError, "healthcheck_evidence_expired_or_invalid"):
            self.registry.assess(
                "openai", IntegrationDomain.CEUNIA_PLATFORM,
                environ={"OPENAI_API_KEY": "placeholder"},
                authorized_scopes=("responses.create",), healthcheck_evidence=evidence,
            )

    def test_undeclared_capability_rejected(self):
        with self.assertRaises(ValueError):
            self.registry.assess(
                "openai", IntegrationDomain.CEUNIA_PLATFORM,
                environ={"OPENAI_API_KEY": "placeholder"},
                required_capabilities=("delete_everything",),
            )

    def test_event_envelope_hashes_metadata_without_retaining_payload(self):
        envelope = make_event_envelope(
            provider="github", domain=IntegrationDomain.CEUNIA_PLATFORM,
            event_type="pull_request.updated",
            payload_metadata={"action": "synchronize", "number": 42},
            correlation_id="test-001",
            occurred_at=datetime(2026, 12, 15, tzinfo=timezone.utc),
        )
        self.assertEqual(len(envelope.payload_hash), 64)
        self.assertNotIn("number", repr(envelope))
        self.assertEqual(envelope.sensitivity, "metadata_only")

    def test_naive_timestamps_rejected(self):
        with self.assertRaises(ValueError):
            make_event_envelope(
                provider="github", domain=IntegrationDomain.CEUNIA_PLATFORM,
                event_type="test", payload_metadata={},
                correlation_id="test", occurred_at=datetime(2026, 12, 15),
            )


if __name__ == "__main__":
    unittest.main()
