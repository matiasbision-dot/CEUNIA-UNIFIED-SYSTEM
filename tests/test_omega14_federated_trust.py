import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from ceunia.omega14_federated_trust import (
    FederationTrust,
    public_key_b64,
    verify_envelope,
)


class Omega14FederationTrustTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.a = FederationTrust(os.path.join(self.tmp.name, "a.db"), "node-A")
        self.b = FederationTrust(os.path.join(self.tmp.name, "b.db"), "node-B")
        self.key = Ed25519PrivateKey.generate()
        self.trusted = {"node-A": public_key_b64(self.key)}
        self.bundle = {
            "protocol": "CEUNIA_OMEGA13_FEDERATION_V1",
            "source_id": "node-A",
            "events": [
                {"event_id": "e1", "event_type": "DECISION", "payload": {"action": "WAIT"}},
                {"event_id": "e2", "event_type": "PRIVATE", "payload": {"secret": "x"}},
            ],
        }
        self.a.grant_consent("c1", "node-B", ["DECISION"])

    def tearDown(self):
        self.a.close()
        self.b.close()
        self.tmp.cleanup()

    def signed(self, recipient="node-B"):
        return self.a.sign_bundle(self.bundle, recipient, self.key)

    def test_sign_and_verify_with_pinned_key(self):
        envelope = self.signed()
        result = self.b.verify_incoming(envelope, self.trusted)
        self.assertTrue(result["valid"])
        self.assertEqual(result["events"], 1)
        self.assertEqual(result["recipient_id"], "node-B")

    def test_tampering_with_bundle_invalidates_signature(self):
        envelope = self.signed()
        envelope["bundle"]["events"][0]["payload"]["action"] = "EXECUTE"
        self.assertEqual(
            verify_envelope(envelope, self.trusted)["reason"],
            "signature_invalid",
        )

    def test_recipient_is_bound_to_signature(self):
        envelope = self.signed()
        envelope["recipient_id"] = "node-C"
        self.assertEqual(
            verify_envelope(envelope, self.trusted)["reason"],
            "signature_invalid",
        )

    def test_envelope_id_is_bound_to_signature(self):
        envelope = self.signed()
        envelope["envelope_id"] = "replaced-id"
        self.assertEqual(
            verify_envelope(envelope, self.trusted)["reason"],
            "signature_invalid",
        )

    def test_created_at_is_bound_to_signature(self):
        envelope = self.signed()
        envelope["created_at"] = (datetime.now(timezone.utc) + timedelta(seconds=1)).isoformat()
        self.assertEqual(
            verify_envelope(envelope, self.trusted)["reason"],
            "signature_invalid",
        )

    def test_key_pin_mismatch(self):
        envelope = self.signed()
        other = Ed25519PrivateKey.generate()
        self.assertEqual(
            verify_envelope(envelope, {"node-A": public_key_b64(other)})["reason"],
            "public_key_pin_mismatch",
        )

    def test_revoked_signer_rejected(self):
        envelope = self.signed()
        self.assertEqual(
            verify_envelope(envelope, self.trusted, {"node-A"})["reason"],
            "signer_revoked",
        )

    def test_recipient_mismatch_is_rejected(self):
        self.a.grant_consent("c2", "node-C", ["DECISION"])
        envelope = self.signed("node-C")
        result = self.b.verify_incoming(envelope, self.trusted)
        self.assertEqual(result["reason"], "recipient_mismatch")

    def test_consent_revocation_stops_future_sharing(self):
        self.a.revoke_consent("c1")
        envelope = self.signed()
        self.assertEqual(envelope["bundle"]["events"], [])

    def test_unconsented_event_type_is_excluded(self):
        envelope = self.signed()
        self.assertEqual(
            [event["event_type"] for event in envelope["bundle"]["events"]],
            ["DECISION"],
        )

    def test_only_owner_can_sign_shared_bundle(self):
        with self.assertRaises(PermissionError):
            self.a.sign_bundle(self.bundle, "node-B", self.key, role="viewer")

    def test_invalid_private_key_type_is_rejected(self):
        with self.assertRaises(TypeError):
            self.a.sign_bundle(self.bundle, "node-B", "not-a-key")

    def test_replayed_envelope_is_rejected(self):
        envelope = self.signed()
        self.assertTrue(self.b.verify_incoming(envelope, self.trusted)["valid"])
        self.assertEqual(
            self.b.verify_incoming(envelope, self.trusted)["reason"],
            "duplicate_envelope",
        )

    def test_expired_consent_is_rejected(self):
        past = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
        with self.assertRaisesRegex(ValueError, "consent_expiry_must_be_future"):
            self.a.grant_consent("expired", "node-C", ["DECISION"], past)


if __name__ == "__main__":
    unittest.main()
