import hashlib
import json
import os
import tempfile
import unittest
from datetime import datetime, timezone

from ceunia.integration.recursive_learning_event_adapter import (
    ConsentRegistryAuthorizer, RecursiveLearningEventAdapter,
)
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.neogenesis_consent import ConsentRegistry
from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia.recursive_meta_learning import RecursivePredictiveMetaLearner
from ceunia_integrations.contracts import EventEnvelope, IntegrationDomain, Provider


def make_event(payload, *, event_id="provider-event-1", sensitivity="internal",
               event_type="metric.observed", occurred_at="2026-12-30T10:00:00Z"):
    digest = hashlib.sha256(json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")).hexdigest()
    at = datetime.fromisoformat(occurred_at.replace("Z", "+00:00"))
    return EventEnvelope(
        event_id=event_id, provider=Provider.GITHUB, tenant_id="tenant-test",
        domain=IntegrationDomain.CEUNIA_PLATFORM, product_id="ceunia-core",
        purpose="quality_metric_learning", resource_type="ci_run",
        event_type=event_type, occurred_at=at, received_at=at,
        correlation_id="corr-0001", schema_version="1.0",
        source_reference="github-actions-run", payload_hash=digest,
        sensitivity=sensitivity,
    )


class RecursiveLearningEventAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp.name, "omega12.sqlite3")
        self.ledger = VerifiableMemory(self.path)
        self.learner = RecursivePredictiveMetaLearner(ledger=self.ledger)
        self.authorized = []

        def authorize(envelope, scope, at):
            self.authorized.append((envelope.event_id, scope, at))
            return {"authorized": True}

        self.adapter = RecursiveLearningEventAdapter(
            learner=self.learner, authorize=authorize,
            metric_fields={"metric.observed": "duration_ms"},
            allowed_providers={Provider.GITHUB},
            allowed_domains={IntegrationDomain.CEUNIA_PLATFORM},
        )

    def tearDown(self):
        self.ledger.close()
        self.temp.cleanup()

    def test_ingests_allowlisted_scalar_event_and_persists_no_raw_payload(self):
        payload = {"duration_ms": 120.5, "private_note": "must-not-be-stored"}
        result = self.adapter.ingest(make_event(payload), payload)
        self.assertEqual(result["status"], "ingested")
        self.assertFalse(result["raw_payload_persisted"])
        self.assertEqual(result["observation"]["observation"], 120.5)
        events = self.ledger.read_events("RECURSIVE_META_LEARNING_STEP")
        self.assertEqual(len(events), 1)
        self.assertNotIn("must-not-be-stored", str(events[0]["payload"]))
        self.assertNotIn("provider-event-1", str(events[0]["payload"]))
        self.assertTrue(self.ledger.verify()["valid"])

    def test_duplicate_delivery_is_idempotent_across_restart(self):
        payload = {"duration_ms": 25}
        first = self.adapter.ingest(make_event(payload), payload)
        self.ledger.close()
        self.ledger = VerifiableMemory(self.path)
        self.learner = RecursivePredictiveMetaLearner(ledger=self.ledger)
        self.adapter = RecursiveLearningEventAdapter(
            learner=self.learner, authorize=lambda *_: True,
            metric_fields={"metric.observed": "duration_ms"},
            allowed_providers={Provider.GITHUB},
            allowed_domains={IntegrationDomain.CEUNIA_PLATFORM},
        )
        duplicate = self.adapter.ingest(make_event(payload), payload)
        self.assertEqual(duplicate["status"], "duplicate")
        self.assertEqual(duplicate["observation"]["next_prediction"],
                         first["observation"]["next_prediction"])
        self.assertEqual(len(self.ledger.read_events("RECURSIVE_META_LEARNING_STEP")), 1)

    def test_rejects_event_id_reuse_with_changed_payload(self):
        first_payload = {"duration_ms": 25}
        self.adapter.ingest(make_event(first_payload), first_payload)
        changed_payload = {"duration_ms": 250}
        with self.assertRaisesRegex(ValueError, "event_id_reused_with_different_source"):
            self.adapter.ingest(make_event(changed_payload), changed_payload)
        self.assertEqual(len(self.ledger.read_events("RECURSIVE_META_LEARNING_STEP")), 1)

    def test_denies_without_verified_authorization(self):
        self.adapter.authorize = lambda *_: {"authorized": False}
        payload = {"duration_ms": 1}
        with self.assertRaisesRegex(PermissionError, "denied"):
            self.adapter.ingest(make_event(payload), payload)
        self.assertEqual(self.ledger.read_events("RECURSIVE_META_LEARNING_STEP"), [])

    def test_rejects_payload_hash_mismatch_and_non_numeric_metric(self):
        payload = {"duration_ms": 2}
        event = make_event(payload)
        altered = {"duration_ms": 3}
        with self.assertRaisesRegex(ValueError, "payload_hash_mismatch"):
            self.adapter.ingest(event, altered)
        bad = {"duration_ms": True}
        with self.assertRaisesRegex(ValueError, "finite_number"):
            self.adapter.ingest(make_event(bad), bad)

    def test_rejects_restricted_events_and_unlisted_types(self):
        payload = {"duration_ms": 2}
        with self.assertRaisesRegex(PermissionError, "sensitivity"):
            self.adapter.ingest(make_event(payload, sensitivity="restricted"), payload)
        with self.assertRaisesRegex(PermissionError, "event_type"):
            self.adapter.ingest(make_event(payload, event_type="free.text"), payload)

    def test_uses_shared_neogenesis_consent_registry_and_honors_revocation(self):
        engine = LivingMemoryEngine(self.ledger)
        registry = ConsentRegistry(
            engine,
            attestation_verifier=lambda action, payload, proof: proof == "verified-test-proof",
            verifier_id="unit-test-verifier",
        )
        scope = "recursive_meta_learning:github:ceunia-core:metric.observed"
        registry.grant(
            subject_ref="tenant-test", scope=scope,
            valid_from="2026-12-30T09:00:00Z",
            valid_until="2026-12-30T12:00:00Z",
            principal_ref="test-principal", evidence_ref="test-consent-evidence",
            attestation_proof="verified-test-proof", grant_id="test-grant",
        )
        authorizer = ConsentRegistryAuthorizer(
            registry, subject_ref_resolver=lambda envelope: envelope.tenant_id
        )
        adapter = RecursiveLearningEventAdapter(
            learner=self.learner, authorize=authorizer,
            metric_fields={"metric.observed": "duration_ms"},
            allowed_providers={Provider.GITHUB},
            allowed_domains={IntegrationDomain.CEUNIA_PLATFORM},
        )
        payload = {"duration_ms": 7}
        self.assertEqual(adapter.ingest(make_event(payload), payload)["status"], "ingested")
        registry.revoke(
            "test-grant", revoked_at="2026-12-30T10:30:00Z",
            revoker_ref="test-principal", reason_code="withdrawn",
            evidence_ref="test-revocation-evidence",
            attestation_proof="verified-test-proof",
        )
        later = make_event(
            {"duration_ms": 8}, event_id="provider-event-2",
            occurred_at="2026-12-30T10:40:00Z",
        )
        with self.assertRaisesRegex(PermissionError, "denied"):
            adapter.ingest(later, {"duration_ms": 8})
        self.assertTrue(registry.verify()["consent_valid"])

    def test_rejects_provider_and_domain_outside_allowlists(self):
        payload = {"duration_ms": 2}
        event = make_event(payload)
        adapter = RecursiveLearningEventAdapter(
            learner=self.learner, authorize=lambda *_: True,
            metric_fields={"metric.observed": "duration_ms"},
            allowed_providers={Provider.OPENAI},
            allowed_domains={IntegrationDomain.ONECLICK},
        )
        with self.assertRaisesRegex(PermissionError, "provider"):
            adapter.ingest(event, payload)


if __name__ == "__main__":
    unittest.main()
