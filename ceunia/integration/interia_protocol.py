"""Transport-neutral INTER-IA protocol with explicit, scoped execution grants.

The broker prepares handoffs without executing them. Delivery invokes a registered
receiver only when a separate, unexpired grant authorizes the requested scope.
This is an in-process reference adapter, not a live MCP/A2A connector.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Mapping
import json
import uuid


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamps must include a timezone")
    return parsed.astimezone(timezone.utc)


def _json_copy(value: Mapping[str, Any]) -> dict[str, Any]:
    try:
        copied = json.loads(json.dumps(dict(value), sort_keys=True))
    except (TypeError, ValueError) as exc:
        raise ValueError("payload must be JSON-serializable") from exc
    if not isinstance(copied, dict):
        raise ValueError("payload must be a JSON object")
    return copied


class EventType(str, Enum):
    HANDOFF_PREPARED = "HANDOFF_PREPARED"
    TASK_DELIVERED = "TASK_DELIVERED"
    TASK_COMPLETED = "TASK_COMPLETED"


@dataclass(frozen=True)
class AgentCapability:
    agent_id: str
    provider_id: str
    supported_tasks: frozenset[str]
    accepted_scopes: frozenset[str]
    available: bool = True

    def __post_init__(self) -> None:
        if not self.agent_id or not self.provider_id:
            raise ValueError("agent_id and provider_id are required")
        if not self.supported_tasks:
            raise ValueError("at least one supported task is required")


@dataclass(frozen=True)
class TaskEnvelope:
    message_id: str
    trace_id: str
    correlation_id: str
    sender_agent: str
    recipient_agent: str
    authorized_by: str
    task_type: str
    required_scope: str
    payload: Mapping[str, Any]
    created_at: str
    evidence_refs: tuple[str, ...] = ()

    @classmethod
    def create(
        cls,
        *,
        trace_id: str,
        correlation_id: str,
        sender_agent: str,
        recipient_agent: str,
        authorized_by: str,
        task_type: str,
        required_scope: str,
        payload: Mapping[str, Any],
        evidence_refs: tuple[str, ...] = (),
        now: datetime | None = None,
    ) -> "TaskEnvelope":
        if not all((trace_id, correlation_id, sender_agent, recipient_agent,
                    authorized_by, task_type, required_scope)):
            raise ValueError("trace, correlation, agents, authorizer, task and scope are required")
        stamp = (now or _utc_now()).astimezone(timezone.utc).isoformat()
        return cls(
            message_id=str(uuid.uuid4()),
            trace_id=trace_id,
            correlation_id=correlation_id,
            sender_agent=sender_agent,
            recipient_agent=recipient_agent,
            authorized_by=authorized_by,
            task_type=task_type,
            required_scope=required_scope,
            payload=_json_copy(payload),
            created_at=stamp,
            evidence_refs=tuple(evidence_refs),
        )


@dataclass(frozen=True)
class ExecutionGrant:
    grant_id: str
    principal: str
    scopes: frozenset[str]
    expires_at: str

    def __post_init__(self) -> None:
        if not self.grant_id or not self.principal or not self.scopes:
            raise ValueError("grant_id, principal and at least one scope are required")
        _parse_time(self.expires_at)


@dataclass(frozen=True)
class TaskResult:
    message_id: str
    trace_id: str
    correlation_id: str
    sender_agent: str
    recipient_agent: str
    result: Mapping[str, Any]
    completed_at: str
    evidence_refs: tuple[str, ...]


@dataclass(frozen=True)
class ProtocolEvent:
    event_type: EventType
    message_id: str
    trace_id: str
    actor: str
    occurred_at: str
    details: Mapping[str, Any] = field(default_factory=dict)


Handler = Callable[[Mapping[str, Any]], Mapping[str, Any]]


class InterIABroker:
    """In-process reference broker; no network calls or implicit authorization."""

    def __init__(self) -> None:
        self._agents: dict[str, tuple[AgentCapability, Handler]] = {}
        self._seen_messages: set[str] = set()
        self._events: list[ProtocolEvent] = []

    @property
    def events(self) -> tuple[ProtocolEvent, ...]:
        return tuple(self._events)

    def register(self, capability: AgentCapability, handler: Handler) -> None:
        if capability.agent_id in self._agents:
            raise ValueError(f"agent already registered: {capability.agent_id}")
        if not callable(handler):
            raise ValueError("handler must be callable")
        self._agents[capability.agent_id] = (capability, handler)

    def prepare_handoff(self, envelope: TaskEnvelope, *, now: datetime | None = None) -> TaskEnvelope:
        if envelope.message_id in self._seen_messages:
            raise ValueError("duplicate message_id")
        sender = self._agents.get(envelope.sender_agent)
        receiver = self._agents.get(envelope.recipient_agent)
        if sender is None or receiver is None:
            raise ValueError("sender and recipient must both be registered")
        sender_cap, _ = sender
        receiver_cap, _ = receiver
        if not sender_cap.available or not receiver_cap.available:
            raise PermissionError("sender or recipient is unavailable")
        if envelope.task_type not in sender_cap.supported_tasks:
            raise ValueError("sender does not declare this task type")
        if envelope.task_type not in receiver_cap.supported_tasks:
            raise ValueError("recipient does not support this task type")
        if envelope.required_scope not in receiver_cap.accepted_scopes:
            raise PermissionError("recipient does not accept the requested scope")
        if _parse_time(envelope.created_at) > (now or _utc_now()):
            raise ValueError("message creation time is in the future")
        self._seen_messages.add(envelope.message_id)
        self._events.append(ProtocolEvent(
            EventType.HANDOFF_PREPARED, envelope.message_id, envelope.trace_id,
            envelope.sender_agent, (now or _utc_now()).astimezone(timezone.utc).isoformat(),
            {"recipient": envelope.recipient_agent, "task_type": envelope.task_type},
        ))
        return envelope

    def deliver(
        self,
        envelope: TaskEnvelope,
        grant: ExecutionGrant,
        *,
        now: datetime | None = None,
    ) -> TaskResult:
        """Deliver a previously prepared handoff under a separate explicit grant."""
        if envelope.message_id not in self._seen_messages:
            raise ValueError("handoff must be prepared before delivery")
        if grant.principal != envelope.authorized_by:
            raise PermissionError("grant principal does not match the declared authorizer")
        if envelope.required_scope not in grant.scopes:
            raise PermissionError("execution grant does not include the required scope")
        current = (now or _utc_now()).astimezone(timezone.utc)
        if current >= _parse_time(grant.expires_at):
            raise PermissionError("execution grant has expired")
        receiver = self._agents.get(envelope.recipient_agent)
        if receiver is None or not receiver[0].available:
            raise PermissionError("recipient is unavailable")
        self._events.append(ProtocolEvent(
            EventType.TASK_DELIVERED, envelope.message_id, envelope.trace_id,
            envelope.sender_agent, current.isoformat(),
            {"recipient": envelope.recipient_agent, "grant_id": grant.grant_id},
        ))
        raw_result = receiver[1](_json_copy(envelope.payload))
        result = _json_copy(raw_result)
        completed = _utc_now().isoformat()
        self._events.append(ProtocolEvent(
            EventType.TASK_COMPLETED, envelope.message_id, envelope.trace_id,
            envelope.recipient_agent, completed, {"result_keys": sorted(result)},
        ))
        return TaskResult(
            message_id=envelope.message_id,
            trace_id=envelope.trace_id,
            correlation_id=envelope.correlation_id,
            sender_agent=envelope.recipient_agent,
            recipient_agent=envelope.sender_agent,
            result=result,
            completed_at=completed,
            evidence_refs=envelope.evidence_refs,
        )
