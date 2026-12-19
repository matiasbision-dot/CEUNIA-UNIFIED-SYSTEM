"""Runnable CEUNIA public demo: scoped agent handoff + offline evidence continuity.

Run from the repository root:
    python -m examples.ceunia_public_demo

All providers and clocks are local fixtures. No network calls or external actions.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json

from ceunia.integration.interia_protocol import (
    AgentCapability, ExecutionGrant, InterIABroker, TaskEnvelope,
)
from ceunia.integration.interia_transport import (
    MCPInMemoryAdapter, AuthorizationGrantV2, TransportRequest,
)
from ceunia.integration.temporal_offline_continuum import OfflineContinuum
from ceunia.integration.temporal_learning_bridge import TemporalLearningBridge
from ceunia.neogenesis_runtime import NeogenesisRuntime


def run_demo() -> dict[str, object]:
    now = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)

    # 1) Two local agents prepare a handoff. Delivery requires a separate grant.
    broker = InterIABroker()
    handler_calls = []

    def observe(payload):
        handler_calls.append(dict(payload))
        return {"summary": f"Observed {payload['item']}", "source": "local-fixture"}

    broker.register(
        AgentCapability("agent-observer", "local-demo", frozenset({"summarize"}),
                        frozenset({"demo:receive"})),
        observe,
    )
    broker.register(
        AgentCapability("agent-coordinator", "local-demo", frozenset({"summarize"}),
                        frozenset({"demo:send"})),
        lambda payload: dict(payload),
    )
    handoff = TaskEnvelope.create(
        trace_id="trace-ceunia-demo-001",
        correlation_id="corr-ceunia-demo-001",
        sender_agent="agent-coordinator",
        recipient_agent="agent-observer",
        authorized_by="human-demo-operator",
        task_type="summarize",
        required_scope="demo:receive",
        payload={"item": "CEUNIA integration evidence"},
        now=now,
    )
    broker.prepare_handoff(handoff, now=now)
    prepared_without_execution = len(broker.events) == 1 and not handler_calls
    grant = ExecutionGrant(
        grant_id="grant-demo-001",
        principal="human-demo-operator",
        scopes=frozenset({"demo:receive"}),
        expires_at=(now + timedelta(minutes=10)).isoformat(),
    )
    handoff_result = broker.deliver(handoff, grant, now=now + timedelta(seconds=1))

    # 2) MCP-shaped in-memory transport checks scoped grant and payload digest.
    transport = MCPInMemoryAdapter(
        adapter_id="ceunia-mcp-demo",
        supported_schema_versions=frozenset({"1.0"}),
        enabled=True,
    )
    transport.register_handler("inspect", lambda payload: {
        "accepted": True, "inspected_keys": sorted(payload),
    })
    request = TransportRequest.create(
        message_id="message-demo-001",
        trace_id="trace-ceunia-demo-002",
        correlation_id="corr-ceunia-demo-002",
        authorized_by="human-demo-operator",
        idempotency_key="idempotency-demo-001",
        task_type="inspect",
        resource_id="demo-resource",
        schema_version="1.0",
        payload={"component": "offline-continuum", "mode": "read-only"},
        created_at=now,
        deadline_at=now + timedelta(minutes=5),
    )
    transport_grant = AuthorizationGrantV2(
        grant_id="grant-transport-demo-001",
        principal="human-demo-operator",
        audience="ceunia-mcp-demo",
        task_type="inspect",
        resource_id="demo-resource",
        nonce="nonce-demo-001",
        scopes=frozenset({"interia:dispatch"}),
        issued_at=now - timedelta(seconds=1),
        expires_at=now + timedelta(minutes=5),
    )
    transport_response = transport.dispatch(
        request, transport_grant, now=now + timedelta(seconds=1)
    )

    # 3) Offline event is hash-chained locally, then imported as UNKNOWN evidence.
    offline = OfflineContinuum(device_id="ceunia-demo-device")
    offline_event = offline.append(
        entity_id="demo-avatar",
        base_version=0,
        event_type="OFFLINE_STATE_OBSERVED",
        payload={"connectivity": "offline", "state": "local-demo"},
        occurred_at=now + timedelta(seconds=2),
        event_id="offline-demo-event-001",
    )
    learning = NeogenesisRuntime()
    import_result = TemporalLearningBridge().import_event(
        source=offline, event=offline_event, target=learning,
    )

    return {
        "demo": "CEUNIA_PUBLIC_INTERIA_OFFLINE_V1",
        "network_calls": 0,
        "external_actions": 0,
        "agent_handoff": {
            "prepared_without_execution": prepared_without_execution,
            "result": dict(handoff_result.result),
            "trace_id_preserved": handoff_result.trace_id == handoff.trace_id,
            "handler_invoked_after_grant": len(handler_calls) == 1,
            "protocol_events": len(broker.events),
        },
        "transport": {
            "protocol": transport_response.protocol.value,
            "accepted": transport_response.result.get("accepted") is True,
            "payload_digest": request.payload_sha256,
            "trace_id_preserved": transport_response.trace_id == request.trace_id,
        },
        "offline_continuity": {
            "local_hash_chain_valid": offline.verify_chain(),
            "learning_chain_valid": learning.verify_chain(),
            "import_disposition": import_result.disposition.value,
            "evidence_level": learning.events[0].evidence_level,
            "action_execution": "NOT_PERFORMED",
        },
    }


def main() -> None:
    result = run_demo()
    print(json.dumps(result, indent=2, sort_keys=True))
    checks = (
        result["agent_handoff"]["prepared_without_execution"],
        result["agent_handoff"]["trace_id_preserved"],
        result["agent_handoff"]["handler_invoked_after_grant"],
        result["transport"]["accepted"],
        result["transport"]["trace_id_preserved"],
        result["offline_continuity"]["local_hash_chain_valid"],
        result["offline_continuity"]["learning_chain_valid"],
        result["offline_continuity"]["evidence_level"] == "unknown",
    )
    if not all(checks):
        raise SystemExit("CEUNIA public demo verification failed")
    print("\nCEUNIA_PUBLIC_DEMO: PASS")


if __name__ == "__main__":
    main()
