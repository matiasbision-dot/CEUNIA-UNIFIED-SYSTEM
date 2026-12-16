import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from ceunia.integration.interia_identity_audit import (
    InMemoryHashChainAuditSink,
    ProviderIdentityProof,
    ReadOnlyProviderGateway,
    ReadOnlyRequest,
    VerifiedIdentity,
)


class FakeVerifier:
    """Test double only; does not perform cryptographic verification."""
    def verify(self, proof, *, now):
        if proof.signature != "test-signature":
            raise PermissionError("signature_invalid")
        return VerifiedIdentity(
            proof.issuer, proof.subject, proof.audience, proof.scopes,
            proof.expires_at, "test-proof-fingerprint"
        )


class FailingAuditSink:
    def append(self, **kwargs):
        raise OSError("audit_store_unavailable")


class InterIAIdentityAuditOmega3Tests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
        self.calls = []
        self.audit = InMemoryHashChainAuditSink()
        self.gateway = ReadOnlyProviderGateway(
            provider_id="provider-alpha",
            trusted_issuer="https://identity.example.test",
            verifier=FakeVerifier(),
            audit_sink=self.audit,
            handlers={
                "health": self.read_handler,
                "capabilities": self.read_handler,
                "describe_resource": self.read_handler,
            },
            enabled=True,
        )

    def read_handler(self, payload):
        self.calls.append(dict(payload))
        return {"status": "ok", "resource": payload.get("resource", "provider")}

    def request(self, **changes):
        values = dict(
            request_id="req-001", trace_id="trace-001", correlation_id="corr-001",
            provider_id="provider-alpha", principal="operator-01",
            operation="health", resource="provider-alpha",
            created_at=self.now - timedelta(seconds=1), payload={"resource": "provider-alpha"},
        )
        values.update(changes)
        return ReadOnlyRequest(**values)

    def proof(self, **changes):
        values = dict(
            issuer="https://identity.example.test", subject="operator-01",
            audience="provider-alpha", scopes=frozenset({"provider:read"}),
            issued_at=self.now - timedelta(minutes=1),
            expires_at=self.now + timedelta(minutes=2),
            nonce="nonce-001", signature="test-signature",
        )
        values.update(changes)
        return ProviderIdentityProof(**values)

    def test_read_only_observation_preserves_trace_and_records_hash_chain(self):
        response = self.gateway.observe(self.request(), self.proof(), now=self.now)
        self.assertEqual(response.trace_id, "trace-001")
        self.assertEqual(response.correlation_id, "corr-001")
        self.assertEqual(response.data["status"], "ok")
        self.assertEqual(len(response.data_sha256), 64)
        self.assertEqual(len(self.audit.events), 2)
        self.assertTrue(self.audit.verify_chain())

    def test_gateway_is_disabled_by_default(self):
        gateway = ReadOnlyProviderGateway(
            provider_id="provider-alpha", trusted_issuer="issuer",
            verifier=FakeVerifier(), audit_sink=self.audit,
            handlers={"health": self.read_handler},
        )
        with self.assertRaisesRegex(PermissionError, "gateway_disabled"):
            gateway.observe(self.request(), self.proof(), now=self.now)
        self.assertEqual(self.calls, [])

    def test_missing_verifier_fails_closed(self):
        gateway = ReadOnlyProviderGateway(
            provider_id="provider-alpha", trusted_issuer="https://identity.example.test",
            verifier=None, audit_sink=self.audit, handlers={"health": self.read_handler}, enabled=True,
        )
        with self.assertRaisesRegex(PermissionError, "identity_verifier_not_configured"):
            gateway.observe(self.request(), self.proof(), now=self.now)
        self.assertEqual(self.calls, [])

    def test_missing_audit_sink_fails_closed(self):
        gateway = ReadOnlyProviderGateway(
            provider_id="provider-alpha", trusted_issuer="https://identity.example.test",
            verifier=FakeVerifier(), audit_sink=None, handlers={"health": self.read_handler}, enabled=True,
        )
        with self.assertRaisesRegex(PermissionError, "audit_sink_not_configured"):
            gateway.observe(self.request(), self.proof(), now=self.now)
        self.assertEqual(self.calls, [])

    def test_wrong_issuer_subject_or_audience_is_rejected(self):
        for proof in (
            self.proof(issuer="untrusted"),
            self.proof(subject="another-user"),
            self.proof(audience="another-provider"),
        ):
            with self.subTest(proof=proof):
                with self.assertRaises(PermissionError):
                    self.gateway.observe(self.request(), proof, now=self.now)
        self.assertEqual(self.calls, [])

    def test_expired_identity_and_missing_read_scope_are_rejected(self):
        expired = self.proof(
            issued_at=self.now - timedelta(minutes=2),
            expires_at=self.now - timedelta(seconds=1),
        )
        no_scope = self.proof(scopes=frozenset({"provider:write"}), nonce="nonce-002")
        for proof in (expired, no_scope):
            with self.assertRaises(PermissionError):
                self.gateway.observe(self.request(), proof, now=self.now)
        self.assertEqual(self.calls, [])

    def test_write_or_arbitrary_operations_are_never_dispatched(self):
        for operation in ("write", "delete", "execute_tool", "admin"):
            with self.subTest(operation=operation):
                with self.assertRaisesRegex(PermissionError, "operation_not_allowlisted"):
                    self.gateway.observe(self.request(operation=operation), self.proof(nonce=operation), now=self.now)
        self.assertEqual(self.calls, [])

    def test_invalid_signature_is_rejected_by_verifier(self):
        with self.assertRaisesRegex(PermissionError, "signature_invalid"):
            self.gateway.observe(self.request(), self.proof(signature="bad"), now=self.now)
        self.assertEqual(self.calls, [])

    def test_nonce_replay_is_rejected(self):
        self.gateway.observe(self.request(), self.proof(), now=self.now)
        with self.assertRaisesRegex(PermissionError, "identity_nonce_replayed"):
            self.gateway.observe(self.request(request_id="req-002"), self.proof(), now=self.now)
        self.assertEqual(len(self.calls), 1)

    def test_audit_store_failure_prevents_provider_call(self):
        gateway = ReadOnlyProviderGateway(
            provider_id="provider-alpha", trusted_issuer="https://identity.example.test",
            verifier=FakeVerifier(), audit_sink=FailingAuditSink(),
            handlers={"health": self.read_handler}, enabled=True,
        )
        with self.assertRaisesRegex(OSError, "audit_store_unavailable"):
            gateway.observe(self.request(), self.proof(), now=self.now)
        self.assertEqual(self.calls, [])

    def test_untrusted_handler_registration_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "handler_operation_not_read_only"):
            ReadOnlyProviderGateway(
                provider_id="provider-alpha", trusted_issuer="issuer",
                verifier=FakeVerifier(), audit_sink=self.audit,
                handlers={"mutate": self.read_handler}, enabled=True,
            )

    def test_request_created_in_future_is_rejected(self):
        request = self.request(created_at=self.now + timedelta(seconds=1))
        with self.assertRaisesRegex(PermissionError, "request_created_in_future"):
            self.gateway.observe(request, self.proof(), now=self.now)
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
