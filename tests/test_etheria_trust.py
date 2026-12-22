import unittest

from ceunia.blockchain.etheria_trust import (
    authenticate_identity, declare_identity, identity_digest,
    revoke_identity, set_unknown, verify_identity_attestation,
    verify_record_integrity,
)


class EtheriaTrustTests(unittest.TestCase):
    def setUp(self):
        self.record = declare_identity(
            identity_id="ceunia:contributor:originator",
            controller="0x" + "1" * 40,
            public_key_fingerprint="a" * 64,
            evidence_hash="b" * 64,
        )

    def signature_verifier(self, **kwargs):
        return {"verified": True, "algorithm": "ed25519",
                "key_fingerprint": "a" * 64, "verification_id": "sig-check-001"}

    def eas_verifier(self, **kwargs):
        return {"verified": True, "schema_uid": "schema-uid-v1",
                "attester": "0x" + "1" * 40, "chain_id": 11155111,
                "transaction_hash": "c" * 64, "block_number": 12345,
                "confirmed": True, "revoked": False,
                "subject_id": kwargs["subject_id"], "controller": kwargs["controller"]}

    def test_declaration_is_never_authentication(self):
        self.assertEqual(self.record["status"], "DECLARED")
        self.assertTrue(verify_record_integrity(self.record))

    def test_signature_verification_authenticates_identity(self):
        result = authenticate_identity(self.record, challenge="n" * 40,
                                        signature="signature", verifier=self.signature_verifier)
        self.assertEqual(result["status"], "AUTHENTICATED")
        self.assertTrue(verify_record_integrity(result))

    def test_cannot_authenticate_without_verified_signature(self):
        with self.assertRaises(ValueError):
            authenticate_identity(self.record, challenge="n" * 40,
                                  signature="signature", verifier=lambda **_: {"verified": False})

    def test_cannot_promote_by_forging_record_status(self):
        forged = dict(self.record)
        forged["status"] = "VERIFIED"
        forged["record_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            verify_identity_attestation(forged, attestation_uid="uid", eas_verifier=self.eas_verifier)

    def test_eas_verification_requires_authentication(self):
        with self.assertRaises(ValueError):
            verify_identity_attestation(self.record, attestation_uid="uid", eas_verifier=self.eas_verifier)

    def test_eas_attestation_verifies_subject_and_chain(self):
        authenticated = authenticate_identity(
            self.record, challenge="n" * 40, signature="signature",
            verifier=self.signature_verifier)
        verified = verify_identity_attestation(
            authenticated, attestation_uid="0x" + "d" * 64,
            eas_verifier=self.eas_verifier)
        self.assertEqual(verified["status"], "VERIFIED")
        self.assertTrue(verify_record_integrity(verified))

    def test_eas_attester_must_be_the_controller(self):
        authenticated = authenticate_identity(
            self.record, challenge="n" * 40, signature="signature",
            verifier=self.signature_verifier)
        def wrong_attester(**kwargs):
            result = self.eas_verifier(**kwargs)
            result["attester"] = "0x" + "2" * 40
            return result
        with self.assertRaises(ValueError):
            verify_identity_attestation(authenticated, attestation_uid="uid",
                                         eas_verifier=wrong_attester)

    def test_eas_wrong_subject_fails_closed(self):
        authenticated = authenticate_identity(
            self.record, challenge="n" * 40, signature="signature",
            verifier=self.signature_verifier)
        def wrong_subject(**kwargs):
            result = self.eas_verifier(**kwargs)
            result["subject_id"] = "0" * 64
            return result
        with self.assertRaises(ValueError):
            verify_identity_attestation(authenticated, attestation_uid="uid",
                                         eas_verifier=wrong_subject)

    def test_revocation_is_explicit_and_verified(self):
        authenticated = authenticate_identity(
            self.record, challenge="n" * 40, signature="signature",
            verifier=self.signature_verifier)
        verified = verify_identity_attestation(
            authenticated, attestation_uid="0x" + "d" * 64,
            eas_verifier=self.eas_verifier)
        revoked = revoke_identity(
            verified, revocation_uid="revocation-uid",
            revocation_verifier=lambda **_: {"verified": True, "transaction_hash": "e" * 64,
                "block_number": 123, "chain_id": 11155111, "revoked": True, "confirmed": True,
                "controller": "0x" + "1" * 40})
        self.assertEqual(revoked["status"], "REVOKED")
        with self.assertRaises(ValueError):
            authenticate_identity(revoked, challenge="n" * 40, signature="sig",
                                  verifier=self.signature_verifier)

    def test_unknown_is_preserved_not_promoted(self):
        unknown = set_unknown(self.record, reason="No external identity proof supplied")
        self.assertEqual(unknown["status"], "UNKNOWN")
        with self.assertRaises(ValueError):
            authenticate_identity(unknown, challenge="n" * 40, signature="sig",
                                  verifier=self.signature_verifier)

    def test_integrity_tampering_is_detected(self):
        changed = dict(self.record)
        changed["controller"] = "0x" + "9" * 40
        self.assertFalse(verify_record_integrity(changed))

    def test_identity_digest_is_deterministic(self):
        self.assertEqual(identity_digest("x", "0x" + "1" * 40, "a" * 64),
                         identity_digest("x", "0x" + "1" * 40, "a" * 64))


if __name__ == "__main__":
    unittest.main()
