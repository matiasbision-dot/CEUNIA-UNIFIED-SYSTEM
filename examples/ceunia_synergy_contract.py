"""Local synthetic rehearsal for CEUNIA SYNERGY Ω contracts."""
from datetime import datetime, timezone
import hashlib

from core.synergy_contracts import (
    A2AAgentCard, A2ATaskEnvelope, MCPToolContract, Protocol,
    SynergyRegistry, ToolRisk,
)


def main() -> None:
    now = datetime.now(timezone.utc)
    digest = hashlib.sha256(b"synthetic-payload").hexdigest()
    registry = SynergyRegistry()
    registry.register_tool(MCPToolContract(
        "catalog", "search_products", digest, ToolRisk.READ_ONLY, False,
    ))
    registry.register_agent(A2AAgentCard(
        "oneclick-orchestrator", "ONECLICK Orchestrator", "1.0.0",
        ("dispatch",), enabled=True,
    ))
    registry.register_agent(A2AAgentCard(
        "inter-ia-catalog", "INTER-IA Catalog Agent", "1.0.0",
        ("search_catalog",), enabled=True,
    ))
    task = A2ATaskEnvelope(
        "demo-task-001", "demo-trace-001", "oneclick-orchestrator",
        "inter-ia-catalog", "search_catalog", digest, now,
    )
    registry.prepare_task(task)
    registry.trace.append(
        trace_id=task.trace_id, span_id="span-dispatch", product_id="oneclick",
        actor_id=task.from_agent, event_type="task_prepared", protocol=Protocol.A2A,
        occurred_at=now, payload_sha256=task.payload_sha256,
    )
    print("CEUNIA SYNERGY Ω | SYNTHETIC CONTRACT REHEARSAL")
    print(f"Registered MCP tools: {len(registry.tools)}")
    print(f"Registered A2A agents: {len(registry.agents)}")
    print(f"Prepared task: {task.task_id}")
    print(f"Trace integrity: {registry.trace.verify()}")
    print("Remote execution: False")
    print("Production integration: False")


if __name__ == "__main__":
    main()
