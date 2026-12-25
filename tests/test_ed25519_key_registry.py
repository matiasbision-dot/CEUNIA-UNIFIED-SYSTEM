from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
import json
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from ceunia.ed25519_key_registry import (
    Ed25519KeyRegistryVerifier,
    TrustedEd25519Key,
    registry_document,
)


NOW = datetime(2026, 12, 22, 15, 0, tzinfo=timezone.utc)
ISSUED = "2026-12-22T14:00:00Z"
EXPIRES = "2026-12-22T16:00:00Z"


class Ed25519RegistryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.private = Ed25519PrivateKey.generate()
        self.public = self.private.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        self.public_b64 = base64.b64encode(self.public).decode("ascii")
        self.fingerprint = hashlib.sha256(self.public).hexdigest()
        self.entry = TrustedEd25519Key(
            key_id="test-key-01",
            issuer="ceunia-test-issuer",
            controller="ceunia-test-controller",
            public_key_b64=self.public_b64,
            public_key_sha256=self.fingerprint,
            status="ACTIVE",
            valid_from="2026-01-01T00:00:00Z",
            valid_until="2027-01-01T00:00:00Z",
        )
        self.payload = {
            "version": 1,
            "issuer": "ceunia-test-issuer",
            "controller": "ceunia-test-controller",
            "principal": "principal-1",
            "approval_id": "approval-1",
            "task_id": "task-1",
            "provider_id": "provider-1",
            "capability": "read",
            "resource": "resource-1",
            "scope": "exact:read",
            "issued_at": ISSUED,
            "expires_at": EXPIRES,
            "nonce": "nonce-123",
            "key_id": "test-key-01",
            "task_digest": "a" * 64,
        }

    def verifier(self, entry: TrustedEd25519Key | None = None) -> Ed25519KeyRegistryVerifier:
        return Ed25519KeyRegistryVerifier([entry or self.entry], now=NOW)

    def signing_bytes(self, payload: dict[str, object] | None = None) -> bytes:
        return json.dumps(
            payload or self.payload, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")

    def signed_message(self) -> tuple[bytes, bytes]:
        message = self.signing_bytes()
        return message, self.private.sign(message)

    def test_valid_ed25519_signature_passes(self) -> None:
        message, signature = self.signed_message()
        self.assertIs(self.verifier()("test-key-01", message, signature), True)

    def test_tampered_signature_fails(self) -> None:
        message, _ = self.signed_message()
        self.assertIs(self.verifier()("test-key-01", message, b"x" * 64), False)

    def test_tampered_payload_fails_signature(self) -> None:
        message, signature = self.signed_message()
        altered = message.replace(b'"scope":"exact:read"', b'"scope":"admin:all"')
        self.assertIs(self.verifier()("test-key-01", altered, signature), False)

    def test_claim_key_id_must_match_selected_registry_entry(self) -> None:
        payload = {**self.payload, "key_id": "other-key"}
        message = self.signing_bytes(payload)
        signature = self.private.sign(message)
        with self.assertRaisesRegex(ValueError, "trusted_key_id_mismatch"):
            self.verifier()("test-key-01", message, signature)

    def test_unknown_key_fails(self) -> None:
        with self.assertRaisesRegex(ValueError, "trusted_key_unknown"):
            self.verifier()("missing", self.signing_bytes(), b"x")

    def test_revoked_key_fails_closed(self) -> None:
        entry = TrustedEd25519Key(**{**self.entry.__dict__, "status": "REVOKED", "revoked_at": NOW.isoformat()})
        with self.assertRaisesRegex(ValueError, "trusted_key_not_active"):
            self.verifier(entry)("test-key-01", self.signing_bytes(), b"x")

    def test_rotated_key_requires_successor_and_is_not_accepted(self) -> None:
        entry = TrustedEd25519Key(**{**self.entry.__dict__, "status": "ROTATED", "successor_key_id": "test-key-02"})
        with self.assertRaisesRegex(ValueError, "trusted_key_not_active"):
            self.verifier(entry)("test-key-01", self.signing_bytes(), b"x")

    def test_expired_registry_key_fails_at_verification_time(self) -> None:
        entry = TrustedEd25519Key(**{**self.entry.__dict__, "valid_until": "2026-12-22T14:30:00Z"})
        with self.assertRaisesRegex(ValueError, "trusted_key_expired_at_verification"):
            self.verifier(entry)("test-key-01", self.signing_bytes(), b"x")

    def test_issuer_binding_fails(self) -> None:
        payload = {**self.payload, "issuer": "other-issuer"}
        message = self.signing_bytes(payload)
        signature = self.private.sign(message)
        with self.assertRaisesRegex(ValueError, "trusted_key_issuer_mismatch"):
            self.verifier()("test-key-01", message, signature)

    def test_controller_binding_fails(self) -> None:
        payload = {**self.payload, "controller": "other-controller"}
        message = self.signing_bytes(payload)
        signature = self.private.sign(message)
        with self.assertRaisesRegex(ValueError, "trusted_key_controller_mismatch"):
            self.verifier()("test-key-01", message, signature)

    def test_public_key_fingerprint_mismatch_rejected_at_load(self) -> None:
        entry = TrustedEd25519Key(**{**self.entry.__dict__, "public_key_sha256": "0" * 64})
        with self.assertRaisesRegex(ValueError, "public_key_fingerprint_mismatch"):
            self.verifier(entry)

    def test_revoked_status_requires_revocation_timestamp(self) -> None:
        entry = TrustedEd25519Key(**{**self.entry.__dict__, "status": "REVOKED"})
        with self.assertRaisesRegex(ValueError, "revoked_key_timestamp_required"):
            self.verifier(entry)

    def test_active_status_rejects_revocation_timestamp(self) -> None:
        entry = TrustedEd25519Key(**{**self.entry.__dict__, "revoked_at": NOW.isoformat()})
        with self.assertRaisesRegex(ValueError, "revocation_timestamp_status_mismatch"):
            self.verifier(entry)

    def test_registry_document_schema_is_versioned(self) -> None:
        document = registry_document([self.entry])
        loaded = Ed25519KeyRegistryVerifier.from_document(document, now=NOW)
        self.assertIsInstance(loaded, Ed25519KeyRegistryVerifier)
        with self.assertRaisesRegex(ValueError, "registry_schema_unsupported"):
            Ed25519KeyRegistryVerifier.from_document({"schema": "wrong", "version": 1, "keys": []}, now=NOW)


if __name__ == "__main__":
    unittest.main()
