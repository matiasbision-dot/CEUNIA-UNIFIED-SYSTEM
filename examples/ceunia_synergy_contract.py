"""Local synthetic rehearsal for CEUNIA SYNERGY Ω contracts."""
from datetime import datetime, timezone
import hashlib

from core.synergy_contracts import (
    A2AAgentCard,
    A2ATaskEnvelope,
    MCPToolContract,
    Protocol,
    SynergyRegistry,
    ToolRisk,
)


def main() -> None:
    now = datetime.now(timezone.utc)
    digest = hashlib.sha256(b"synthetic-payload").hexdigest()
    registry = SynergyRegistry()
    registry.register_tool(MCPToolContract(
        server_id="catalog",
        tool_name="search_products",
        input_schema_sha256=digest,
        risk=ToolRisk.READ_ONLY,
        requires_user_approval=False,
    ))
    registry.register_agent(A2AAgentCard(
        agent_id="oneclick-orchestrator",
        display_name="ONECLICK Orchestrator",
        protocol_version="1.0.0",
        skills=("dispatch",),
        enabled=True,
    ))
    registry.register_agent(A2AAgentCard(
        agent_id="inter-ia-catalog",
        display_name="INTER-IA Catalog Agent",
        protocol_version="1.0.0",
        skills=("search_catalog",),
        enabled=True,
    ))
    task = A2ATaskEnvelope(
        task_id="demo-task-001",
        trace_id="demo-trace-001",
        from_agent="oneclick-orchestrator",
        to_agent="inter-ia-catalog",
        skill="search_catalog",
        payload_sha256=digest,
        created_at=now,
    )
    registry.prepare_task(task)
    registry.trace.append(
        trace_id=task.trace_id,
        span_id="span-dispatch",
        product_id="oneclick",
        actor_id=task.from_agent,
        event_type="task_prepared",
        protocol=Protocol.A2A,
        occurred_at=now,
        payload_sha256=task.payload_sha256,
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
