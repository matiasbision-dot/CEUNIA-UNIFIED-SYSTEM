import asyncio
import hashlib
import json
import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

from ceunia.integration.mcp_server_omega1 import (
    capabilities_document,
    hash_payload,
    status_document,
    validate_interia_request,
)


class MCPOmega1ContractTests(unittest.TestCase):
    def test_status_is_explicit_about_non_connected_providers(self):
        status = status_document()
        self.assertEqual(status["transport"], "stdio")
        self.assertFalse(status["external_provider_connections"])
        self.assertFalse(status["external_actions_enabled"])
        self.assertFalse(status["durable_audit"])

    def test_capabilities_are_read_only_and_do_not_expose_dispatch(self):
        document = capabilities_document()
        names = {item["name"] for item in document["capabilities"]}
        self.assertEqual(
            names,
            {
                "ceunia_status",
                "ceunia_capabilities",
                "ceunia_hash_payload",
                "ceunia_validate_interia_request",
            },
        )
        self.assertFalse(document["write_tools"])
        self.assertFalse(document["autonomous_execution"])
        self.assertNotIn("ceunia_dispatch", names)

    def test_hash_payload_is_canonical_and_deterministic(self):
        first = hash_payload({"b": 2, "a": 1})
        second = hash_payload({"a": 1, "b": 2})
        expected = hashlib.sha256(b'{"a":1,"b":2}').hexdigest()
        self.assertEqual(first, second)
        self.assertEqual(first["sha256"], expected)

    def test_request_validation_preserves_trace_and_never_dispatches(self):
        now = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)
        result = validate_interia_request(
            message_id="msg-1",
            trace_id="trace-1",
            correlation_id="corr-1",
            authorized_by="human-operator",
            idempotency_key="idem-1",
            task_type="summarize",
            resource_id="dataset-1",
            schema_version="1.0",
            payload={"text": "CEUNIA"},
            created_at=now.isoformat(),
            deadline_at=(now + timedelta(minutes=2)).isoformat(),
        )
        self.assertTrue(result["valid"])
        self.assertEqual(result["trace_id"], "trace-1")
        self.assertEqual(len(result["payload_sha256"]), 64)
        self.assertFalse(result["dispatch_performed"])
        self.assertFalse(result["execution_authorized"])

    def test_request_validation_rejects_timezone_naive_timestamps(self):
        with self.assertRaisesRegex(ValueError, "must_include_timezone"):
            validate_interia_request(
                message_id="msg-1",
                trace_id="trace-1",
                correlation_id="corr-1",
                authorized_by="human-operator",
                idempotency_key="idem-1",
                task_type="summarize",
                resource_id="dataset-1",
                schema_version="1.0",
                payload={"text": "CEUNIA"},
                created_at="2026-12-16T12:00:00",
                deadline_at="2026-12-16T12:02:00Z",
            )

    def test_request_validation_rejects_expired_deadline(self):
        now = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)
        with self.assertRaisesRegex(ValueError, "deadline_must_follow_creation"):
            validate_interia_request(
                message_id="msg-1",
                trace_id="trace-1",
                correlation_id="corr-1",
                authorized_by="human-operator",
                idempotency_key="idem-1",
                task_type="summarize",
                resource_id="dataset-1",
                schema_version="1.0",
                payload={"text": "CEUNIA"},
                created_at=now.isoformat(),
                deadline_at=now.isoformat(),
            )


class MCPOmega1SDKHandshakeTests(unittest.IsolatedAsyncioTestCase):
    async def test_official_sdk_stdio_initialize_and_tool_discovery(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        env = dict(os.environ)
        env["PYTHONPATH"] = os.getcwd()
        parameters = StdioServerParameters(
            command=sys.executable,
            args=["-m", "ceunia.integration.mcp_server_omega1"],
            env=env,
        )
        async with stdio_client(parameters) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                initialized = await session.initialize()
                self.assertIsNotNone(initialized.serverInfo)
                response = await session.list_tools()
                names = {tool.name for tool in response.tools}
                self.assertIn("ceunia_status", names)
                self.assertIn("ceunia_capabilities", names)
                self.assertIn("ceunia_hash_payload", names)
                self.assertIn("ceunia_validate_interia_request", names)
                self.assertNotIn("ceunia_dispatch", names)


if __name__ == "__main__":
    unittest.main()
