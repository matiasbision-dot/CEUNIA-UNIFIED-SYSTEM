import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from ceunia.integration.interia_transport import (
    A2AInMemoryAdapter,
    AuthorizationGrantV2,
    MCPInMemoryAdapter,
    TransportProtocol,
    TransportRequest,
)


class InterIATransportOmega2Tests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
        self.calls = []
        self.adapters = (
            MCPInMemoryAdapter(adapter_id="mcp-local", supported_schema_versions=frozenset({"1.0"}), enabled=True),
            A2AInMemoryAdapter(adapter_id="a2a-local", supported_schema_versions=frozenset({"1.0"}), enabled=True),
        )
        for adapter in self.adapters:
            adapter.register_handler("summarize", self.handler)

    def handler(self, payload):
        self.calls.append(dict(payload))
        return {"summary": payload["text"].lower(), "items": 1}

    def request(self, *, key="idem-001", payload=None):
        return TransportRequest.create(
            message_id="msg-001", trace_id="trace-001", correlation_id="corr-001",
            authorized_by="human-operator", idempotency_key=key, task_type="summarize", resource_id="dataset-01",
            schema_version="1.0", payload=payload or {"text": "CEUNIA"},
            created_at=self.now, deadline_at=self.now + timedelta(minutes=2),
        )

    def grant(self, adapter, *, nonce="nonce-001", **changes):
        values = dict(
            grant_id="grant-001", principal="human-operator",
            audience=adapter.adapter_id, task_type="summarize",
            resource_id="dataset-01", nonce=nonce,
            scopes=frozenset({"interia:dispatch"}),
            issued_at=self.now - timedelta(seconds=1),
            expires_at=self.now + timedelta(minutes=1),
        )
        values.update(changes)
        return AuthorizationGrantV2(**values)

    def test_mcp_and_a2a_adapters_preserve_common_trace_contract(self):
        for adapter in self.adapters:
            with self.subTest(protocol=adapter.protocol):
                response = adapter.dispatch(self.request(), self.grant(adapter), now=self.now)
                self.assertEqual(response.trace_id, "trace-001")
                self.assertEqual(response.correlation_id, "corr-001")
                self.assertEqual(response.protocol, adapter.protocol)
                self.assertEqual(response.result["summary"], "ceunia")
                self.assertEqual(len(response.result_sha256), 64)

    def test_adapter_is_disabled_by_default(self):
        adapter = MCPInMemoryAdapter(adapter_id="mcp-off", supported_schema_versions=frozenset({"1.0"}))
        adapter.register_handler("summarize", self.handler)
        with self.assertRaisesRegex(PermissionError, "adapter_disabled"):
            adapter.dispatch(self.request(), self.grant(adapter), now=self.now)
        self.assertEqual(self.calls, [])

    def test_schema_version_must_be_supported(self):
        adapter = self.adapters[0]
        request = replace(self.request(), schema_version="2.0")
        with self.assertRaisesRegex(ValueError, "schema_version_not_supported"):
            adapter.dispatch(request, self.grant(adapter), now=self.now)
        self.assertEqual(self.calls, [])

    def test_grant_audience_is_bound_to_adapter(self):
        adapter = self.adapters[0]
        grant = self.grant(adapter, audience="another-adapter")
        with self.assertRaisesRegex(PermissionError, "grant_audience_mismatch"):
            adapter.dispatch(self.request(), grant, now=self.now)

    def test_grant_task_and_resource_are_bound(self):
        adapter = self.adapters[0]
        with self.assertRaisesRegex(PermissionError, "grant_task_mismatch"):
            adapter.dispatch(self.request(), self.grant(adapter, task_type="delete"), now=self.now)
        with self.assertRaisesRegex(PermissionError, "grant_resource_mismatch"):
            adapter.dispatch(self.request(), self.grant(adapter, resource_id="other"), now=self.now)
        self.assertEqual(self.calls, [])

    def test_expired_grant_and_expired_request_are_rejected(self):
        adapter = self.adapters[0]
        expired = self.grant(adapter, issued_at=self.now - timedelta(minutes=2), expires_at=self.now - timedelta(seconds=1))
        with self.assertRaisesRegex(PermissionError, "grant_expired"):
            adapter.dispatch(self.request(), expired, now=self.now)
        expired_request = replace(self.request(), created_at=self.now - timedelta(seconds=30), deadline_at=self.now)
        with self.assertRaisesRegex(TimeoutError, "request_deadline_expired"):
            adapter.dispatch(expired_request, self.grant(adapter), now=self.now)
        self.assertEqual(self.calls, [])

    def test_nonce_cannot_be_reused_for_a_different_request(self):
        adapter = self.adapters[0]
        adapter.dispatch(self.request(), self.grant(adapter), now=self.now)
        other_request = self.request(key="idem-002")
        with self.assertRaisesRegex(PermissionError, "grant_nonce_replayed"):
            adapter.dispatch(other_request, self.grant(adapter), now=self.now)
        self.assertEqual(len(self.calls), 1)

    def test_idempotent_retry_returns_cached_response_without_reexecution(self):
        adapter = self.adapters[0]
        request, grant = self.request(), self.grant(adapter)
        first = adapter.dispatch(request, grant, now=self.now)
        second = adapter.dispatch(request, grant, now=self.now)
        self.assertFalse(first.replayed_from_cache)
        self.assertTrue(second.replayed_from_cache)
        self.assertEqual(first.result_sha256, second.result_sha256)
        self.assertEqual(len(self.calls), 1)

    def test_idempotency_key_cannot_be_rebound_to_different_payload(self):
        adapter = self.adapters[0]
        request = self.request()
        adapter.dispatch(request, self.grant(adapter), now=self.now)
        changed = self.request(payload={"text": "different"})
        with self.assertRaisesRegex(ValueError, "idempotency_key_payload_conflict"):
            adapter.dispatch(changed, self.grant(adapter, nonce="nonce-002"), now=self.now)
        self.assertEqual(len(self.calls), 1)

    def test_payload_digest_is_checked_before_dispatch(self):
        adapter = self.adapters[0]
        request = replace(self.request(), payload_sha256="0" * 64)
        with self.assertRaisesRegex(ValueError, "payload_digest_mismatch"):
            adapter.dispatch(request, self.grant(adapter), now=self.now)
        self.assertEqual(self.calls, [])


    def test_grant_principal_must_match_declared_authorizer(self):
        adapter = self.adapters[0]
        grant = self.grant(adapter, principal="different-principal")
        with self.assertRaisesRegex(PermissionError, "grant_principal_mismatch"):
            adapter.dispatch(self.request(), grant, now=self.now)
        self.assertEqual(self.calls, [])

    def test_future_created_request_is_rejected(self):
        adapter = self.adapters[0]
        future_request = replace(
            self.request(),
            created_at=self.now + timedelta(seconds=1),
            deadline_at=self.now + timedelta(minutes=3),
        )
        with self.assertRaisesRegex(ValueError, "request_creation_time_is_in_future"):
            adapter.dispatch(future_request, self.grant(adapter), now=self.now)
        self.assertEqual(self.calls, [])

    def test_missing_dispatch_scope_is_rejected(self):
        adapter = self.adapters[0]
        grant = self.grant(adapter, scopes=frozenset({"read"}))
        with self.assertRaisesRegex(PermissionError, "grant_scope_missing"):
            adapter.dispatch(self.request(), grant, now=self.now)
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
