import unittest
from datetime import datetime, timedelta, timezone

from ceunia.integration.interia_protocol import (
    AgentCapability, EventType, ExecutionGrant, InterIABroker, TaskEnvelope,
)


class InterIATests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
        self.broker = InterIABroker()
        self.received = []
        self.broker.register(
            AgentCapability("agent-a", "provider-a", frozenset({"summarize"}),
                            frozenset({"read_context"})),
            lambda payload: {"summary_request": payload["text"]},
        )
        self.broker.register(
            AgentCapability("agent-b", "provider-b", frozenset({"summarize"}),
                            frozenset({"read_context"})),
            self.receiver,
        )
        self.envelope = TaskEnvelope.create(
            trace_id="trace-001", correlation_id="corr-001",
            sender_agent="agent-a", recipient_agent="agent-b",
            authorized_by="human-operator", task_type="summarize",
            required_scope="read_context", payload={"text": "CEUNIA"},
            evidence_refs=("sha256:abc123",), now=self.now,
        )
        self.grant = ExecutionGrant(
            "grant-001", "human-operator", frozenset({"read_context"}),
            (self.now + timedelta(minutes=5)).isoformat(),
        )

    def receiver(self, payload):
        self.received.append(payload)
        return {"summary": payload["text"].lower(), "confidence": 0.9}

    def test_prepare_does_not_execute(self):
        self.broker.prepare_handoff(self.envelope, now=self.now)
        self.assertEqual(self.received, [])
        self.assertEqual(self.broker.events[-1].event_type, EventType.HANDOFF_PREPARED)

    def test_explicit_grant_delivers_and_preserves_trace(self):
        self.broker.prepare_handoff(self.envelope, now=self.now)
        result = self.broker.deliver(self.envelope, self.grant, now=self.now)
        self.assertEqual(result.result["summary"], "ceunia")
        self.assertEqual(result.trace_id, "trace-001")
        self.assertEqual(result.correlation_id, "corr-001")
        self.assertEqual(result.evidence_refs, ("sha256:abc123",))
        self.assertEqual(self.broker.events[-1].event_type, EventType.TASK_COMPLETED)

    def test_missing_grant_scope_is_rejected(self):
        self.broker.prepare_handoff(self.envelope, now=self.now)
        invalid = ExecutionGrant(
            "grant-002", "human-operator", frozenset({"write_data"}),
            (self.now + timedelta(minutes=5)).isoformat(),
        )
        with self.assertRaises(PermissionError):
            self.broker.deliver(self.envelope, invalid, now=self.now)
        self.assertEqual(self.received, [])

    def test_wrong_principal_is_rejected(self):
        self.broker.prepare_handoff(self.envelope, now=self.now)
        invalid = ExecutionGrant(
            "grant-003", "other-principal", frozenset({"read_context"}),
            (self.now + timedelta(minutes=5)).isoformat(),
        )
        with self.assertRaises(PermissionError):
            self.broker.deliver(self.envelope, invalid, now=self.now)

    def test_expired_grant_is_rejected(self):
        self.broker.prepare_handoff(self.envelope, now=self.now)
        invalid = ExecutionGrant(
            "grant-004", "human-operator", frozenset({"read_context"}),
            (self.now - timedelta(seconds=1)).isoformat(),
        )
        with self.assertRaises(PermissionError):
            self.broker.deliver(self.envelope, invalid, now=self.now)

    def test_unknown_task_is_rejected(self):
        invalid = TaskEnvelope.create(
            trace_id="trace-002", correlation_id="corr-002",
            sender_agent="agent-a", recipient_agent="agent-b",
            authorized_by="human-operator", task_type="execute_payment",
            required_scope="read_context", payload={}, now=self.now,
        )
        with self.assertRaises(ValueError):
            self.broker.prepare_handoff(invalid, now=self.now)

    def test_duplicate_handoff_is_rejected(self):
        self.broker.prepare_handoff(self.envelope, now=self.now)
        with self.assertRaises(ValueError):
            self.broker.prepare_handoff(self.envelope, now=self.now)


if __name__ == "__main__":
    unittest.main()
