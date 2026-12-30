import os
import tempfile
import unittest

from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.neogenesis_consent import ConsentRegistry
from ceunia.neogenesis_engine import NeogenesisEngine, NeogenesisObservation
from ceunia.omega12_verifiable_memory import VerifiableMemory


def verifier(action, payload, proof):
    return proof == f"proof:{action}:{payload.get('grant_id')}"


class VerifiedConsentIngestionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = VerifiableMemory(os.path.join(self.tmp.name, "ceunia.sqlite3"))
        self.memory = LivingMemoryEngine(self.ledger)
        self.registry = ConsentRegistry(
            self.memory, attestation_verifier=verifier,
            verifier_id="test-fixture-verifier",
        )
        self.engine = NeogenesisEngine(
            memory_engine=self.memory, consent_registry=self.registry,
            require_verified_consent=True,
        )

    def tearDown(self):
        self.ledger.close()
        self.tmp.cleanup()

    def grant(self, subject, grant_id):
        self.registry.grant(
            grant_id=grant_id, subject_ref=subject,
            scope="neogenesis:observation",
            valid_from="2026-12-30T00:00:00Z",
            valid_until="2027-01-30T00:00:00Z",
            principal_ref=f"principal:{subject}",
            evidence_ref=f"consent-proof:{grant_id}",
            attestation_proof=f"proof:grant:{grant_id}",
        )

    def observation(self, event_id, at):
        return NeogenesisObservation(
            event_id=event_id, occurred_at=at,
            entity_ids=("entity-a", "entity-b"),
            relation_type="co_creation", context_id="context-a",
            outcome="shared_artifact", evidence_ref=f"artifact:{event_id}",
            consented_entity_ids=("entity-a", "entity-b"),
            provenance="observed",
            consent_subject_refs=("subject-hash-a", "subject-hash-b"),
        )

    def test_missing_consent_fails_closed_before_runtime_append(self):
        with self.assertRaisesRegex(PermissionError, "neogenesis_observation_consent_missing_or_revoked"):
            self.engine.ingest(self.observation("no-consent", "2026-12-30T12:00:00Z"))
        self.assertEqual(self.engine.runtime.events, ())

    def test_all_participants_need_active_verified_consent(self):
        self.grant("subject-hash-a", "grant-a")
        with self.assertRaisesRegex(PermissionError, "neogenesis_observation_consent_missing_or_revoked"):
            self.engine.ingest(self.observation("one-consent", "2026-12-30T12:00:00Z"))
        self.assertEqual(self.engine.runtime.events, ())
        self.grant("subject-hash-b", "grant-b")
        self.engine.ingest(self.observation("both-consent", "2026-12-30T12:00:00Z"))
        self.assertEqual(len(self.engine.runtime.events), 1)
        payload = self.engine.runtime.events[0].content
        self.assertIn('"consent_mode":"verified"', payload)
        self.assertIn('"consent_grant_ids":["grant-a","grant-b"]', payload)
        self.assertNotIn("subject-hash-a", payload)
        self.assertNotIn("entity-a", payload)

    def test_revocation_blocks_subsequent_observations(self):
        self.grant("subject-hash-a", "grant-a")
        self.grant("subject-hash-b", "grant-b")
        self.engine.ingest(self.observation("before-revocation", "2026-12-30T12:00:00Z"))
        self.registry.revoke(
            "grant-a", revoked_at="2026-12-30T12:01:00Z",
            revoker_ref="principal:subject-hash-a",
            reason_code="consent_withdrawn",
            evidence_ref="withdrawal:grant-a",
            attestation_proof="proof:revoke:grant-a",
        )
        with self.assertRaisesRegex(PermissionError, "neogenesis_observation_consent_missing_or_revoked"):
            self.engine.ingest(self.observation("after-revocation", "2026-12-30T12:02:00Z"))
        self.assertEqual(len(self.engine.runtime.events), 1)
        self.assertTrue(self.registry.verify()["valid"])

    def test_verified_mode_requires_registry_and_same_ledger(self):
        with self.assertRaisesRegex(ValueError, "verified_consent_registry_required"):
            NeogenesisEngine(require_verified_consent=True)
        other_ledger = VerifiableMemory(os.path.join(self.tmp.name, "other.sqlite3"))
        other_registry = ConsentRegistry(other_memory := LivingMemoryEngine(other_ledger),
                                         attestation_verifier=verifier)
        try:
            with self.assertRaisesRegex(ValueError, "consent_registry_must_share_living_memory_ledger"):
                NeogenesisEngine(memory_engine=self.memory, consent_registry=other_registry)
        finally:
            other_ledger.close()


if __name__ == "__main__":
    unittest.main()
