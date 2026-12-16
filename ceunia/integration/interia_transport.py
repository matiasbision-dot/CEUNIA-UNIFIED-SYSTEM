"""INTER-IA Ω2 transport conformance harness.

MCP/A2A-shaped in-memory adapters for contract testing. This module performs no
network I/O and is not a production MCP or A2A client/server implementation.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Callable, Mapping


class TransportProtocol(str, Enum):
    MCP = "mcp"
    A2A = "a2a"


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _canonical(value: Mapping[str, Any]) -> dict[str, Any]:
    try:
        result = json.loads(json.dumps(dict(value), sort_keys=True, separators=(",", ":")))
    except (TypeError, ValueError) as exc:
        raise ValueError("payload_must_be_json_object") from exc
    if not isinstance(result, dict):
        raise ValueError("payload_must_be_json_object")
    return result


def payload_digest(payload: Mapping[str, Any]) -> str:
    normalized = _canonical(payload)
    raw = json.dumps(normalized, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class TransportRequest:
    message_id: str
    trace_id: str
    correlation_id: str
    authorized_by: str
    idempotency_key: str
    task_type: str
    resource_id: str
    schema_version: str
    payload: Mapping[str, Any]
    payload_sha256: str
    created_at: datetime
    deadline_at: datetime

    @classmethod
    def create(
        cls, *, message_id: str, trace_id: str, correlation_id: str, authorized_by: str,
        idempotency_key: str, task_type: str, resource_id: str,
        schema_version: str, payload: Mapping[str, Any],
        created_at: datetime, deadline_at: datetime,
    ) -> "TransportRequest":
        normalized = _canonical(payload)
        request = cls(
            message_id, trace_id, correlation_id, authorized_by, idempotency_key, task_type,
            resource_id, schema_version, normalized, payload_digest(normalized),
            _utc(created_at, "created_at"), _utc(deadline_at, "deadline_at"),
        )
        request.validate()
        return request

    def validate(self) -> None:
        required = (
            self.message_id, self.trace_id, self.correlation_id, self.authorized_by, self.idempotency_key,
            self.task_type, self.resource_id, self.schema_version,
        )
        if any(not isinstance(item, str) or not item.strip() for item in required):
            raise ValueError("request_identifiers_and_contract_fields_required")
        _utc(self.created_at, "created_at")
        _utc(self.deadline_at, "deadline_at")
        if self.deadline_at <= self.created_at:
            raise ValueError("deadline_must_follow_creation")
        if payload_digest(self.payload) != self.payload_sha256:
            raise ValueError("payload_digest_mismatch")


@dataclass(frozen=True)
class AuthorizationGrantV2:
    """Reference grant envelope; NOT a signed or cryptographically verified credential."""
    grant_id: str
    principal: str
    audience: str
    task_type: str
    resource_id: str
    nonce: str
    scopes: frozenset[str]
    issued_at: datetime
    expires_at: datetime

    def validate(self, *, now: datetime) -> None:
        if any(not isinstance(value, str) or not value.strip() for value in (
            self.grant_id, self.principal, self.audience, self.task_type,
            self.resource_id, self.nonce,
        )):
            raise ValueError("grant_fields_required")
        if not self.scopes or any(not isinstance(s, str) or not s.strip() for s in self.scopes):
            raise ValueError("grant_scopes_required")
        issued = _utc(self.issued_at, "issued_at")
        expires = _utc(self.expires_at, "expires_at")
        current = _utc(now, "now")
        if expires <= issued:
            raise PermissionError("grant_expiry_must_follow_issue_time")
        if current < issued:
            raise PermissionError("grant_not_yet_valid")
        if current >= expires:
            raise PermissionError("grant_expired")


@dataclass(frozen=True)
class TransportResponse:
    message_id: str
    trace_id: str
    correlation_id: str
    adapter_id: str
    protocol: TransportProtocol
    result: Mapping[str, Any]
    result_sha256: str
    completed_at: datetime
    replayed_from_cache: bool = False


Handler = Callable[[Mapping[str, Any]], Mapping[str, Any]]


class InMemoryTransportAdapter:
    """Deterministic local adapter used to test MCP/A2A contract parity."""

    protocol: TransportProtocol

    def __init__(
        self, *, adapter_id: str, protocol: TransportProtocol,
        supported_schema_versions: frozenset[str], enabled: bool = False,
    ) -> None:
        if not adapter_id or not supported_schema_versions:
            raise ValueError("adapter_id_and_schema_versions_required")
        self.adapter_id = adapter_id
        self.protocol = protocol
        self.supported_schema_versions = frozenset(supported_schema_versions)
        self.enabled = enabled
        self._handlers: dict[str, Handler] = {}
        self._used_nonces: set[tuple[str, str]] = set()
        self._idempotency: dict[str, tuple[str, TransportResponse]] = {}

    def register_handler(self, task_type: str, handler: Handler) -> None:
        if not task_type or task_type in self._handlers or not callable(handler):
            raise ValueError("invalid_or_duplicate_task_handler")
        self._handlers[task_type] = handler

    def dispatch(
        self, request: TransportRequest, grant: AuthorizationGrantV2,
        *, now: datetime | None = None,
    ) -> TransportResponse:
        current = _utc(now or datetime.now(timezone.utc), "now")
        request.validate()
        grant.validate(now=current)

        if not self.enabled:
            raise PermissionError("adapter_disabled")
        if request.created_at > current:
            raise ValueError("request_creation_time_is_in_future")
        if grant.principal != request.authorized_by:
            raise PermissionError("grant_principal_mismatch")
        if request.schema_version not in self.supported_schema_versions:
            raise ValueError("schema_version_not_supported")
        if grant.audience != self.adapter_id:
            raise PermissionError("grant_audience_mismatch")
        if grant.task_type != request.task_type:
            raise PermissionError("grant_task_mismatch")
        if grant.resource_id != request.resource_id:
            raise PermissionError("grant_resource_mismatch")
        if "interia:dispatch" not in grant.scopes:
            raise PermissionError("grant_scope_missing")
        if current >= request.deadline_at:
            raise TimeoutError("request_deadline_expired")
        if request.task_type not in self._handlers:
            raise ValueError("task_handler_not_registered")

        cached = self._idempotency.get(request.idempotency_key)
        if cached is not None:
            prior_digest, prior_response = cached
            if prior_digest != request.payload_sha256:
                raise ValueError("idempotency_key_payload_conflict")
            return TransportResponse(
                prior_response.message_id, prior_response.trace_id,
                prior_response.correlation_id, prior_response.adapter_id,
                prior_response.protocol, prior_response.result,
                prior_response.result_sha256, prior_response.completed_at, True,
            )

        nonce_key = (grant.principal, grant.nonce)
        if nonce_key in self._used_nonces:
            raise PermissionError("grant_nonce_replayed")

        # Consume the nonce before calling the handler: a failing handler cannot replay it.
        self._used_nonces.add(nonce_key)
        raw_result = self._handlers[request.task_type](_canonical(request.payload))
        result = _canonical(raw_result)
        response = TransportResponse(
            request.message_id, request.trace_id, request.correlation_id,
            self.adapter_id, self.protocol, result, payload_digest(result), current,
        )
        self._idempotency[request.idempotency_key] = (request.payload_sha256, response)
        return response


class MCPInMemoryAdapter(InMemoryTransportAdapter):
    def __init__(self, *, adapter_id: str, supported_schema_versions: frozenset[str],
                 enabled: bool = False) -> None:
        super().__init__(adapter_id=adapter_id, protocol=TransportProtocol.MCP,
                         supported_schema_versions=supported_schema_versions, enabled=enabled)


class A2AInMemoryAdapter(InMemoryTransportAdapter):
    def __init__(self, *, adapter_id: str, supported_schema_versions: frozenset[str],
                 enabled: bool = False) -> None:
        super().__init__(adapter_id=adapter_id, protocol=TransportProtocol.A2A,
                         supported_schema_versions=supported_schema_versions, enabled=enabled)
