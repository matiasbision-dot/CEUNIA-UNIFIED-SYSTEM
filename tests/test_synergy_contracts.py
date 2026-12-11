from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import unittest

from core.synergy_contracts import (
    A2AAgentCard,
    A2ATaskEnvelope,
    MCPToolContract,
    Protocol,
    SynergyRegistry,
    TaskState,
    ToolRisk,
    TraceLedger,
)


NOW = datetime(2026, 12, 11, 12, tzinfo=timezone.utc)
DIGEST = hashlib.sha256(b"synthetic").hexdigest()


class SynergyContractTests(unittest.TestCase):
    def test_mcp_read_tool_contract_can_be_registered_disabled(self):
        registry = SynergyRegistry()
        contract = MCPToolContract(
            "catalog", "search", DIGEST, ToolRisk.READ_ONLY,
            requires_user_approval=False,
        )
        registry.register_tool(contract)
        self.assertFalse(registry.tools[("catalog", "search")].enabled)

    def test_mcp_side_effect_requires_explicit_approval_policy(self):
        with self.assertRaisesRegex(ValueError, "side_effect_tool_requires_user_approval"):
            MCPToolContract(
                "commerce", "place_order", DIGEST, ToolRisk.EXTERNAL_SIDE_EFFECT,
                requires_user_approval=False,
            )

    def test_mcp_duplicate_contract_rejected(self):
        registry = SynergyRegistry()
        item = MCPToolContract("catalog", "search", DIGEST, ToolRisk.READ_ONLY, False)
        registry.register_tool(item)
        with self.assertRaisesRegex(ValueError, "already_registered"):
            registry.register_tool(item)

    def test_a2a_task_requires_registered_enabled_agents_and_advertised_skill(self):
        registry = SynergyRegistry()
        registry.register_agent(A2AAgentCard("orchestrator", "Orchestrator", "1.0", ("dispatch",), enabled=True))
        registry.register_agent(A2AAgentCard("catalog", "Catalog Agent", "1.0", ("search",), enabled=True))
        task = A2ATaskEnvelope(
            "task-1", "trace-1", "orchestrator", "catalog", "search",
            DIGEST, NOW,
        )
        self.assertEqual(registry.prepare_task(task), task)

    def test_a2a_unenabled_agent_cannot_receive_task(self):
        registry = SynergyRegistry()
        registry.register_agent(A2AAgentCard("orchestrator", "Orchestrator", "1.0", ("dispatch",), enabled=True))
        registry.register_agent(A2AAgentCard("catalog", "Catalog Agent", "1.0", ("search",)))
        task = A2ATaskEnvelope("task-1", "trace-1", "orchestrator", "catalog", "search", DIGEST, NOW)
        with self.assertRaisesRegex(ValueError, "not_enabled"):
            registry.prepare_task(task)

    def test_a2a_unknown_skill_rejected(self):
        registry = SynergyRegistry()
        registry.register_agent(A2AAgentCard("orchestrator", "Orchestrator", "1.0", ("dispatch",), enabled=True))
        registry.register_agent(A2AAgentCard("catalog", "Catalog Agent", "1.0", ("search",), enabled=True))
        task = A2ATaskEnvelope("task-1", "trace-1", "orchestrator", "catalog", "purchase", DIGEST, NOW)
        with self.assertRaisesRegex(ValueError, "skill_not_advertised"):
            registry.prepare_task(task)

    def test_a2a_endpoint_requires_https(self):
        with self.assertRaisesRegex(ValueError, "endpoint_must_use_https"):
            A2AAgentCard("agent", "Agent", "1.0", ("search",), endpoint="http://example.test")

    def test_trace_ledger_hash_chain_verifies(self):
        ledger = TraceLedger()
        first = ledger.append(
            trace_id="trace-1", span_id="span-1", product_id="oneclick",
            actor_id="orchestrator", event_type="task_created",
            protocol=Protocol.A2A, occurred_at=NOW, payload_sha256=DIGEST,
        )
        ledger.append(
            trace_id="trace-1", span_id="span-2", parent_span_id="span-1",
            product_id="oneclick", actor_id="catalog", event_type="tool_result",
            protocol=Protocol.MCP, occurred_at=NOW, payload_sha256=DIGEST,
        )
        self.assertEqual(first.sequence, 1)
        self.assertTrue(ledger.verify())
        self.assertEqual(len(ledger.records), 2)

    def test_trace_ledger_detects_tampered_record(self):
        ledger = TraceLedger()
        ledger.append(
            trace_id="trace-1", span_id="span-1", product_id="oneclick",
            actor_id="orchestrator", event_type="task_created",
            protocol=Protocol.A2A, occurred_at=NOW, payload_sha256=DIGEST,
        )
        tampered = replace(ledger.records[0], event_type="payment_sent")
        self.assertFalse(ledger.verify((tampered,)))

    def test_trace_records_store_digest_not_payload(self):
        ledger = TraceLedger()
        ledger.append(
            trace_id="trace-1", span_id="span-1", product_id="fit",
            actor_id="user", event_type="observation_recorded",
            protocol=Protocol.INTERNAL, occurred_at=NOW, payload_sha256=DIGEST,
        )
        self.assertFalse(hasattr(ledger.records[0], "payload"))


if __name__ == "__main__":
    unittest.main()
