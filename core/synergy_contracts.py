"""CEUNIA SYNERGY Ω: framework-neutral MCP/A2A contracts and trace ledger.

This module defines local experimental contracts. It does not implement network
transports, MCP clients/servers, A2A endpoints, authentication, or tool execution.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import hashlib
import json
import re
from typing import Iterable


_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")


class Protocol(str, Enum):
    INTERNAL = "internal"
    MCP = "mcp"
    A2A = "a2a"


class ToolRisk(str, Enum):
    READ_ONLY = "read_only"
    WRITE = "write"
    EXTERNAL_SIDE_EFFECT = "external_side_effect"


class TaskState(str, Enum):
    SUBMITTED = "submitted"
    WORKING = "working"
    INPUT_REQUIRED = "input_required"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELED = "canceled"


def _identifier(value: str, field: str) -> None:
    if not isinstance(value, str) or not _IDENTIFIER.fullmatch(value):
        raise ValueError(f"{field}_invalid")


def _digest(value: str, field: str) -> None:
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        raise ValueError(f"{field}_must_be_sha256")


def _aware(value: datetime, field: str) -> None:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field}_must_be_timezone_aware")


@dataclass(frozen=True)
class MCPToolContract:
    server_id: str
    tool_name: str
    input_schema_sha256: str
    risk: ToolRisk
    requires_user_approval: bool
    enabled: bool = False

    def __post_init__(self) -> None:
        _identifier(self.server_id, "server_id")
        _identifier(self.tool_name, "tool_name")
        _digest(self.input_schema_sha256, "input_schema_sha256")
        if not isinstance(self.risk, ToolRisk):
            raise ValueError("tool_risk_invalid")
        if not isinstance(self.requires_user_approval, bool) or not isinstance(self.enabled, bool):
            raise ValueError("tool_policy_flags_must_be_boolean")
        if self.risk in (ToolRisk.WRITE, ToolRisk.EXTERNAL_SIDE_EFFECT) and not self.requires_user_approval:
            raise ValueError("side_effect_tool_requires_user_approval")


@dataclass(frozen=True)
class A2AAgentCard:
    agent_id: str
    display_name: str
    protocol_version: str
    skills: tuple[str, ...]
    auth_required: bool = True
    enabled: bool = False
    endpoint: str | None = None

    def __post_init__(self) -> None:
        _identifier(self.agent_id, "agent_id")
        if not isinstance(self.display_name, str) or not self.display_name.strip():
            raise ValueError("agent_display_name_required")
        if not isinstance(self.protocol_version, str) or not self.protocol_version.strip():
            raise ValueError("a2a_protocol_version_required")
        if not isinstance(self.skills, tuple) or not self.skills:
            raise ValueError("agent_skills_must_be_nonempty_tuple")
        for skill in self.skills:
            _identifier(skill, "skill")
        if len(set(self.skills)) != len(self.skills):
            raise ValueError("agent_skills_must_be_unique")
        if not isinstance(self.auth_required, bool) or not isinstance(self.enabled, bool):
            raise ValueError("agent_policy_flags_must_be_boolean")
        if self.endpoint is not None:
            if not isinstance(self.endpoint, str) or not self.endpoint.startswith("https://"):
                raise ValueError("agent_endpoint_must_use_https")


@dataclass(frozen=True)
class A2ATaskEnvelope:
    task_id: str
    trace_id: str
    from_agent: str
    to_agent: str
    skill: str
    payload_sha256: str
    created_at: datetime
    requires_user_approval: bool = True
    state: TaskState = TaskState.SUBMITTED

    def __post_init__(self) -> None:
        for field in ("task_id", "trace_id", "from_agent", "to_agent", "skill"):
            _identifier(getattr(self, field), field)
        _digest(self.payload_sha256, "payload_sha256")
        _aware(self.created_at, "created_at")
        if self.from_agent == self.to_agent:
            raise ValueError("task_sender_and_recipient_must_differ")
        if not isinstance(self.requires_user_approval, bool):
            raise ValueError("requires_user_approval_must_be_boolean")
        if not isinstance(self.state, TaskState):
            raise ValueError("task_state_invalid")


@dataclass(frozen=True)
class TraceRecord:
    sequence: int
    trace_id: str
    span_id: str
    parent_span_id: str | None
    product_id: str
    actor_id: str
    event_type: str
    protocol: Protocol
    occurred_at: datetime
    payload_sha256: str
    previous_hash: str
    record_hash: str


class TraceLedger:
    """In-memory append-only, hash-linked metadata ledger; payloads are not stored."""

    def __init__(self) -> None:
        self._records: list[TraceRecord] = []

    @property
    def records(self) -> tuple[TraceRecord, ...]:
        return tuple(self._records)

    def append(
        self,
        *,
        trace_id: str,
        span_id: str,
        product_id: str,
        actor_id: str,
        event_type: str,
        protocol: Protocol,
        occurred_at: datetime,
        payload_sha256: str,
        parent_span_id: str | None = None,
    ) -> TraceRecord:
        for value, field in (
            (trace_id, "trace_id"), (span_id, "span_id"),
            (product_id, "product_id"), (actor_id, "actor_id"),
            (event_type, "event_type"),
        ):
            _identifier(value, field)
        if parent_span_id is not None:
            _identifier(parent_span_id, "parent_span_id")
        if not isinstance(protocol, Protocol):
            raise ValueError("trace_protocol_invalid")
        _aware(occurred_at, "occurred_at")
        _digest(payload_sha256, "payload_sha256")
        previous_hash = self._records[-1].record_hash if self._records else "0" * 64
        sequence = len(self._records) + 1
        fields = {
            "sequence": sequence,
            "trace_id": trace_id,
            "span_id": span_id,
            "parent_span_id": parent_span_id,
            "product_id": product_id,
            "actor_id": actor_id,
            "event_type": event_type,
            "protocol": protocol.value,
            "occurred_at": occurred_at.isoformat(),
            "payload_sha256": payload_sha256,
            "previous_hash": previous_hash,
        }
        record_hash = hashlib.sha256(
            json.dumps(fields, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        record = TraceRecord(
            sequence=sequence, trace_id=trace_id, span_id=span_id,
            parent_span_id=parent_span_id, product_id=product_id,
            actor_id=actor_id, event_type=event_type, protocol=protocol,
            occurred_at=occurred_at, payload_sha256=payload_sha256,
            previous_hash=previous_hash, record_hash=record_hash,
        )
        self._records.append(record)
        return record

    def verify(self, records: Iterable[TraceRecord] | None = None) -> bool:
        items = tuple(self._records if records is None else records)
        previous_hash = "0" * 64
        for expected_sequence, record in enumerate(items, start=1):
            if record.sequence != expected_sequence or record.previous_hash != previous_hash:
                return False
            fields = {
                "sequence": record.sequence,
                "trace_id": record.trace_id,
                "span_id": record.span_id,
                "parent_span_id": record.parent_span_id,
                "product_id": record.product_id,
                "actor_id": record.actor_id,
                "event_type": record.event_type,
                "protocol": record.protocol.value,
                "occurred_at": record.occurred_at.isoformat(),
                "payload_sha256": record.payload_sha256,
                "previous_hash": record.previous_hash,
            }
            expected_hash = hashlib.sha256(
                json.dumps(fields, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ).hexdigest()
            if record.record_hash != expected_hash:
                return False
            previous_hash = record.record_hash
        return True


class SynergyRegistry:
    """Local capability registry. Registration never enables execution by itself."""

    def __init__(self) -> None:
        self.tools: dict[tuple[str, str], MCPToolContract] = {}
        self.agents: dict[str, A2AAgentCard] = {}
        self.trace = TraceLedger()

    def register_tool(self, contract: MCPToolContract) -> None:
        if not isinstance(contract, MCPToolContract):
            raise ValueError("mcp_tool_contract_required")
        key = (contract.server_id, contract.tool_name)
        if key in self.tools:
            raise ValueError("mcp_tool_contract_already_registered")
        self.tools[key] = contract

    def register_agent(self, card: A2AAgentCard) -> None:
        if not isinstance(card, A2AAgentCard):
            raise ValueError("a2a_agent_card_required")
        if card.agent_id in self.agents:
            raise ValueError("a2a_agent_already_registered")
        self.agents[card.agent_id] = card

    def prepare_task(self, task: A2ATaskEnvelope) -> A2ATaskEnvelope:
        if not isinstance(task, A2ATaskEnvelope):
            raise ValueError("a2a_task_envelope_required")
        sender = self.agents.get(task.from_agent)
        recipient = self.agents.get(task.to_agent)
        if sender is None or recipient is None:
            raise ValueError("a2a_agent_not_registered")
        if not sender.enabled or not recipient.enabled:
            raise ValueError("a2a_agent_not_enabled")
        if task.skill not in recipient.skills:
            raise ValueError("recipient_skill_not_advertised")
        return task
