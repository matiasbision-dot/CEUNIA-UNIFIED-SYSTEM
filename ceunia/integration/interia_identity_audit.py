"""INTER-IA Ω3 read-only provider identity and evidence boundary.

This is a fail-closed reference contract. Identity verification and durable audit
storage are injected ports; this module does not implement network transport,
provider credentials, or cryptographic signature verification.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Mapping, Protocol
import hashlib
import json


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _canonical(value: Mapping[str, Any]) -> dict[str, Any]:
    try:
        copied = json.loads(json.dumps(dict(value), sort_keys=True, separators=(",", ":")))
    except (TypeError, ValueError) as exc:
        raise ValueError("payload_must_be_json_object") from exc
    if not isinstance(copied, dict):
        raise ValueError("payload_must_be_json_object")
    return copied


def digest(value: Mapping[str, Any]) -> str:
    raw = json.dumps(_canonical(value), sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class ProviderIdentityProof:
    issuer: str
    subject: str
    audience: str
    scopes: frozenset[str]
    issued_at: datetime
    expires_at: datetime
    nonce: str
    signature: str

    def validate_shape(self) -> None:
        if any(not isinstance(v, str) or not v.strip() for v in (
            self.issuer, self.subject, self.audience, self.nonce, self.signature
        )):
            raise ValueError("identity_proof_fields_required")
        if not self.scopes or any(not isinstance(s, str) or not s.strip() for s in self.scopes):
            raise ValueError("identity_proof_scopes_required")
        issued, expires = _utc(self.issued_at, "issued_at"), _utc(self.expires_at, "expires_at")
        if expires <= issued:
            raise PermissionError("identity_proof_expiry_must_follow_issue_time")


@dataclass(frozen=True)
class VerifiedIdentity:
    issuer: str
    subject: str
    audience: str
    scopes: frozenset[str]
    expires_at: datetime
    proof_fingerprint: str


class IdentityVerifier(Protocol):
    def verify(self, proof: ProviderIdentityProof, *, now: datetime) -> VerifiedIdentity:
        """Validate signature, issuer trust, claims and expiry; raise on any failure."""
        ...


@dataclass(frozen=True)
class ReadOnlyRequest:
    request_id: str
    trace_id: str
    correlation_id: str
    provider_id: str
    principal: str
    operation: str
    resource: str
    created_at: datetime
    payload: Mapping[str, Any]

    def validate(self) -> None:
        if any(not isinstance(v, str) or not v.strip() for v in (
            self.request_id, self.trace_id, self.correlation_id, self.provider_id,
            self.principal, self.operation, self.resource
        )):
            raise ValueError("request_identifiers_required")
        _utc(self.created_at, "created_at")
        _canonical(self.payload)


@dataclass(frozen=True)
class AuditEvent:
    sequence: int
    event_type: str
    request_id: str
    trace_id: str
    occurred_at: datetime
    details: Mapping[str, Any]
    previous_hash: str
    event_hash: str


class AuditSink(Protocol):
    def append(self, *, event_type: str, request: ReadOnlyRequest,
               details: Mapping[str, Any], now: datetime) -> AuditEvent:
        """Append atomically and return the committed event with its chain hash."""
        ...


class InMemoryHashChainAuditSink:
    """Test-only volatile sink. It is NOT durable storage."""

    def __init__(self) -> None:
        self._events: list[AuditEvent] = []

    @property
    def events(self) -> tuple[AuditEvent, ...]:
        return tuple(self._events)

    def append(self, *, event_type: str, request: ReadOnlyRequest,
               details: Mapping[str, Any], now: datetime) -> AuditEvent:
        current = _utc(now, "now")
        previous = self._events[-1].event_hash if self._events else "0" * 64
        body = {
            "sequence": len(self._events) + 1,
            "event_type": event_type,
            "request_id": request.request_id,
            "trace_id": request.trace_id,
            "occurred_at": current.isoformat(),
            "details": _canonical(details),
            "previous_hash": previous,
        }
        event_hash = hashlib.sha256(
            json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        event = AuditEvent(
            body["sequence"], event_type, request.request_id, request.trace_id,
            current, body["details"], previous, event_hash
        )
        self._events.append(event)
        return event

    def verify_chain(self) -> bool:
        previous = "0" * 64
        for index, event in enumerate(self._events, start=1):
            body = {
                "sequence": index,
                "event_type": event.event_type,
                "request_id": event.request_id,
                "trace_id": event.trace_id,
                "occurred_at": event.occurred_at.isoformat(),
                "details": _canonical(event.details),
                "previous_hash": previous,
            }
            expected = hashlib.sha256(
                json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ).hexdigest()
            if event.sequence != index or event.previous_hash != previous or event.event_hash != expected:
                return False
            previous = event.event_hash
        return True


@dataclass(frozen=True)
class ReadOnlyResponse:
    request_id: str
    trace_id: str
    correlation_id: str
    provider_id: str
    principal: str
    operation: str
    data: Mapping[str, Any]
    data_sha256: str
    audit_start_hash: str
    audit_complete_hash: str
    completed_at: datetime


ReadHandler = Callable[[Mapping[str, Any]], Mapping[str, Any]]


class ReadOnlyProviderGateway:
    """Allowlisted read-only gateway. No write, mutation, or arbitrary tool dispatch."""

    ALLOWED_OPERATIONS = frozenset({"health", "capabilities", "describe_resource"})

    def __init__(self, *, provider_id: str, trusted_issuer: str,
                 verifier: IdentityVerifier | None, audit_sink: AuditSink | None,
                 handlers: Mapping[str, ReadHandler], enabled: bool = False) -> None:
        if not provider_id or not trusted_issuer:
            raise ValueError("provider_id_and_trusted_issuer_required")
        if set(handlers) - self.ALLOWED_OPERATIONS:
            raise ValueError("handler_operation_not_read_only_or_not_allowlisted")
        self.provider_id = provider_id
        self.trusted_issuer = trusted_issuer
        self.verifier = verifier
        self.audit_sink = audit_sink
        self.handlers = dict(handlers)
        self.enabled = enabled
        self._used_nonces: set[tuple[str, str]] = set()

    def observe(self, request: ReadOnlyRequest, proof: ProviderIdentityProof,
                *, now: datetime | None = None) -> ReadOnlyResponse:
        current = _utc(now or datetime.now(timezone.utc), "now")
        request.validate()
        proof.validate_shape()
        if not self.enabled:
            raise PermissionError("gateway_disabled")
        if self.verifier is None:
            raise PermissionError("identity_verifier_not_configured")
        if self.audit_sink is None:
            raise PermissionError("audit_sink_not_configured")
        if request.provider_id != self.provider_id:
            raise PermissionError("provider_id_mismatch")
        if request.created_at > current:
            raise PermissionError("request_created_in_future")
        if current < proof.issued_at or current >= proof.expires_at:
            raise PermissionError("identity_proof_not_current")
        if proof.issuer != self.trusted_issuer:
            raise PermissionError("untrusted_issuer")
        if proof.subject != request.principal:
            raise PermissionError("identity_subject_mismatch")
        if proof.audience != self.provider_id:
            raise PermissionError("identity_audience_mismatch")
        if request.operation not in self.ALLOWED_OPERATIONS or request.operation not in self.handlers:
            raise PermissionError("operation_not_allowlisted")
        if "provider:read" not in proof.scopes:
            raise PermissionError("read_scope_missing")
        nonce_key = (proof.subject, proof.nonce)
        if nonce_key in self._used_nonces:
            raise PermissionError("identity_nonce_replayed")

        identity = self.verifier.verify(proof, now=current)
        if (identity.issuer != self.trusted_issuer or identity.subject != request.principal
                or identity.audience != self.provider_id or "provider:read" not in identity.scopes
                or current >= _utc(identity.expires_at, "verified_expiry")):
            raise PermissionError("verified_identity_claims_mismatch")

        # Persist intent before the provider read. If append fails, no handler is called.
        start = self.audit_sink.append(
            event_type="READ_REQUEST_AUTHORIZED", request=request,
            details={"operation": request.operation, "resource": request.resource,
                     "principal": identity.subject, "proof_fingerprint": identity.proof_fingerprint},
            now=current,
        )
        self._used_nonces.add(nonce_key)
        data = _canonical(self.handlers[request.operation](_canonical(request.payload)))
        completed = _utc(now or datetime.now(timezone.utc), "completed_at")
        finish = self.audit_sink.append(
            event_type="READ_RESPONSE_RECORDED", request=request,
            details={"operation": request.operation, "resource": request.resource,
                     "data_sha256": digest(data), "start_event_hash": start.event_hash},
            now=completed,
        )
        return ReadOnlyResponse(
            request.request_id, request.trace_id, request.correlation_id,
            self.provider_id, identity.subject, request.operation, data, digest(data),
            start.event_hash, finish.event_hash, completed,
        )
