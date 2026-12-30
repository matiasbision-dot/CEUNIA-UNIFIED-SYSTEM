import os
import tempfile
import unittest

from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.neogenesis_consent import ConsentRegistry
from ceunia.omega12_verifiable_memory import VerifiableMemory


def test_verifier(action, payload, proof):
    return proof == f"test-proof:{action}:{payload.get('grant_id')}"


class NeogenesisConsentRegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "ceunia.sqlite3")
        self.ledger = VerifiableMemory(self.path)
        self.memory = LivingMemoryEngine(self.ledger)
        self.registry = ConsentRegistry(
            self.memory, attestation_verifier=test_verifier,
            verifier_id="test-only-verifier",
        )

    def tearDown(self):
        self.ledger.close()
        self.tmp.cleanup()

    def grant(self, *, grant_id="grant-1", subject="subject-hash-1"):
        return self.registry.grant(
            grant_id=grant_id, subject_ref=subject,
            scope="neogenesis:observation",
            valid_from="2026-12-30T00:00:00Z",
            valid_until="2027-01-30T00:00:00Z",
            principal_ref="principal-hash-1",
            evidence_ref="consent-artifact:1",
            attestation_proof=f"test-proof:grant:{grant_id}",
        )

    def test_exact_scope_and_validity_window(self):
        self.grant()
        self.assertTrue(self.registry.authorize(
            "subject-hash-1", "neogenesis:observation",
            at="2026-12-30T12:00:00Z")["authorized"])
        self.assertFalse(self.registry.authorize(
            "subject-hash-1", "neogenesis:catalog",
            at="2026-12-30T12:00:00Z")["authorized"])
        self.assertFalse(self.registry.authorize(
            "subject-hash-1", "neogenesis:observation",
            at="2027-01-30T00:00:00Z")["authorized"])

    def test_revocation_blocks_future_authorization(self):
        self.grant()
        result = self.registry.revoke(
            "grant-1", revoked_at="2026-12-31T00:00:00Z",
            revoker_ref="principal-hash-1", reason_code="consent_withdrawn",
            evidence_ref="withdrawal-artifact:1",
            attestation_proof="test-proof:revoke:grant-1",
        )
        self.assertFalse(result["already_recorded"])
        # Historical observations before withdrawal remain authorized;
        # the withdrawal blocks authorization at and after its timestamp.
        self.assertTrue(self.registry.authorize(
            "subject-hash-1", "neogenesis:observation",
            at="2026-12-30T12:00:00Z")["authorized"])
        self.assertFalse(self.registry.authorize(
            "subject-hash-1", "neogenesis:observation",
            at="2026-12-31T00:00:00Z")["authorized"])
        self.assertFalse(self.registry.authorize(
            "subject-hash-1", "neogenesis:observation",
            at="2027-01-01T00:00:00Z")["authorized"])
        self.assertTrue(self.registry.verify()["valid"])

    def test_missing_verifier_fails_closed(self):
        registry = ConsentRegistry(self.memory)
        with self.assertRaisesRegex(PermissionError, "trusted_attestation_verifier_not_configured"):
            registry.grant(
                subject_ref="subject-hash-1", scope="neogenesis:observation",
                valid_from="2026-12-30T00:00:00Z", valid_until="2027-01-30T00:00:00Z",
                principal_ref="principal-hash-1", evidence_ref="consent-artifact:1",
                attestation_proof="unverified",
            )

    def test_rejected_attestation_does_not_write(self):
        before = self.ledger.db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        with self.assertRaisesRegex(PermissionError, "attestation_rejected"):
            self.registry.grant(
                grant_id="grant-bad", subject_ref="subject-hash-1",
                scope="neogenesis:observation",
                valid_from="2026-12-30T00:00:00Z", valid_until="2027-01-30T00:00:00Z",
                principal_ref="principal-hash-1", evidence_ref="consent-artifact:1",
                attestation_proof="wrong",
            )
        after = self.ledger.db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        self.assertEqual(before, after)

    def test_grant_is_idempotent_and_conflicts_are_rejected(self):
        first = self.grant()
        second = self.grant()
        self.assertFalse(first["already_recorded"])
        self.assertTrue(second["already_recorded"])
        with self.assertRaisesRegex(RuntimeError, "consent_grant_id_conflict"):
            self.registry.grant(
                grant_id="grant-1", subject_ref="different-subject",
                scope="neogenesis:observation",
                valid_from="2026-12-30T00:00:00Z", valid_until="2027-01-30T00:00:00Z",
                principal_ref="principal-hash-1", evidence_ref="consent-artifact:1",
                attestation_proof="test-proof:grant:grant-1",
            )

    def test_revoke_requires_existing_grant_and_is_idempotent(self):
        with self.assertRaisesRegex(KeyError, "consent_grant_not_found"):
            self.registry.revoke(
                "missing", revoked_at="2026-12-31T00:00:00Z",
                revoker_ref="principal-hash-1", reason_code="withdrawn",
                evidence_ref="withdrawal:1", attestation_proof="test-proof:revoke:missing",
            )
        self.grant()
        args = dict(
            revoked_at="2026-12-31T00:00:00Z", revoker_ref="principal-hash-1",
            reason_code="consent_withdrawn", evidence_ref="withdrawal-artifact:1",
            attestation_proof="test-proof:revoke:grant-1",
        )
        self.assertFalse(self.registry.revoke("grant-1", **args)["already_recorded"])
        self.assertTrue(self.registry.revoke("grant-1", **args)["already_recorded"])

    def test_ledger_integrity_and_consent_semantics(self):
        self.grant()
        self.assertTrue(self.registry.verify()["valid"])
        self.assertEqual(self.registry.verify()["grants"], 1)


if __name__ == "__main__":
    unittest.main()
