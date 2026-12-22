"""Tests for the signed approval claim contract (verifier behavior injected)."""
import base64
from datetime import datetime, timezone
import hashlib
import unittest

from ceunia.signed_approval import (
    ApprovalExpectation, SignedApprovalClaim, verify_signed_approval,
)


class SignedApprovalContractTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
        self.digest = hashlib.sha256(b"canonical task payload").hexdigest()
        self.claim = SignedApprovalClaim(
            issuer="ceunia-controller",
            controller="controller-01",
            principal="user-01",
            approval_id="approval-01",
            task_id="task-01",
            provider_id="provider-01",
            capability="send_message",
            resource="account:123",
            scope="messages:create",
            issued_at="2026-12-22T11:59:00Z",
            expires_at="2026-12-22T12:05:00Z",
            nonce="nonce-unique-01",
            key_id="controller-key-01",
            task_digest=self.digest,
            signature_b64=base64.b64encode(b"test-signature").decode("ascii"),
        )
        self.expected = ApprovalExpectation(
            issuer="ceunia-controller", controller="controller-01",
            principal="user-01", task_id="task-01",
            provider_id="provider-01", capability="send_message",
            resource="account:123", scope="messages:create",
            task_digest=self.digest, controller="controller-01",
        )
        self.verifier = lambda key_id, message, signature: (
            key_id == "controller-key-01"
            and message == self.claim.signing_bytes()
            and signature == b"test-signature"
        )

    def test_accepts_matching_claim_and_returns_fingerprint(self):
        result = verify_signed_approval(
            self.claim, expected=self.expected, verifier=self.verifier, now=self.now
        )
        self.assertEqual(result, self.claim.fingerprint())

    def test_rejects_wrong_provider(self):
        wrong = ApprovalExpectation(**{**self.expected.__dict__, "provider_id": "other"})
        with self.assertRaisesRegex(ValueError, "provider_id_mismatch"):
            verify_signed_approval(self.claim, expected=wrong, verifier=self.verifier, now=self.now)

    def test_rejects_wrong_scope(self):
        wrong = ApprovalExpectation(**{**self.expected.__dict__, "scope": "messages:delete"})
        with self.assertRaisesRegex(ValueError, "scope_mismatch"):
            verify_signed_approval(self.claim, expected=wrong, verifier=self.verifier, now=self.now)

    def test_rejects_wrong_task_digest(self):
        wrong = ApprovalExpectation(**{**self.expected.__dict__, "task_digest": "0" * 64})
        with self.assertRaisesRegex(ValueError, "task_digest_mismatch"):
            verify_signed_approval(self.claim, expected=wrong, verifier=self.verifier, now=self.now)

    def test_rejects_expired_claim(self):
        with self.assertRaisesRegex(ValueError, "claim_expired"):
            verify_signed_approval(self.claim, expected=self.expected, verifier=self.verifier,
                                   now=datetime(2026, 12, 22, 12, 6, tzinfo=timezone.utc))

    def test_rejects_future_issued_claim(self):
        future = SignedApprovalClaim(**{
            **self.claim.__dict__, "issued_at": "2026-12-22T12:01:00Z"
        })
        with self.assertRaisesRegex(ValueError, "claim_not_yet_valid"):
            verify_signed_approval(future, expected=self.expected, verifier=self.verifier, now=self.now)

    def test_rejects_missing_verifier(self):
        with self.assertRaisesRegex(ValueError, "trusted_signature_verifier_required"):
            verify_signed_approval(self.claim, expected=self.expected, verifier=None, now=self.now)

    def test_rejects_invalid_signature(self):
        with self.assertRaisesRegex(ValueError, "signature_invalid"):
            verify_signed_approval(self.claim, expected=self.expected,
                                   verifier=lambda *_: False, now=self.now)

    def test_rejects_verifier_exception_closed(self):
        def broken(*_):
            raise RuntimeError("registry unavailable")
        with self.assertRaisesRegex(ValueError, "signature_verification_failed_closed"):
            verify_signed_approval(self.claim, expected=self.expected, verifier=broken, now=self.now)


    def test_rejects_wrong_issuer(self):
        wrong = ApprovalExpectation(**{**self.expected.__dict__, "issuer": "untrusted-issuer"})
        with self.assertRaisesRegex(ValueError, "issuer_mismatch"):
            verify_signed_approval(self.claim, expected=wrong, verifier=self.verifier, now=self.now)

    def test_rejects_wrong_controller(self):
        wrong = ApprovalExpectation(**{**self.expected.__dict__, "controller": "other-controller"})
        with self.assertRaisesRegex(ValueError, "controller_mismatch"):
            verify_signed_approval(self.claim, expected=wrong, verifier=self.verifier, now=self.now)

    def test_rejects_non_datetime_clock(self):
        with self.assertRaisesRegex(ValueError, "now_datetime_required"):
            verify_signed_approval(self.claim, expected=self.expected, verifier=self.verifier, now="2026-12-22T12:00:00Z")

    def test_signature_covers_all_claim_fields(self):
        changed = SignedApprovalClaim(**{**self.claim.__dict__, "resource": "account:999"})
        self.assertNotEqual(changed.signing_bytes(), self.claim.signing_bytes())


if __name__ == "__main__":
    unittest.main()
