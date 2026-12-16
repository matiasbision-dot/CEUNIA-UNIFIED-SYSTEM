"""Local, fail-closed runtime exposed through the CEUNIA MCP server.

The first release is deliberately read-only with respect to external systems.
It stores only hashes and decision metadata in a bounded in-memory audit chain.
It does not persist raw prompts or payload values, call providers, or execute
actions. Durable audit storage and live provider adapters are later phases.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from typing import Any, Mapping

from ceunia.opportunity import OpportunityCandidate, assess_opportunity

_ZERO_HASH = "0" * 64
_SCHEMA_VERSION = "ceunia.mcp.audit.v1"


def _canonical(value: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError("payload_must_be_object")
    try:
        encoded = json.dumps(
            dict(value), ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        )
        result = json.loads(encoded)
    except (TypeError, ValueError, json.JSONDecodeError):
        raise ValueError("payload_must_be_json_object") from None
    if not isinstance(result, dict):
        raise ValueError("payload_must_be_object")
    return result


def _digest(value: Mapping[str, Any]) -> str:
    encoded = json.dumps(
        _canonical(value), ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False,
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


@dataclass(frozen=True)
class AuditEvent:
    sequence: int
    schema_version: str
    event_type: str
    occurred_at: str
    details: Mapping[str, Any]
    previous_hash: str
    event_hash: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class CEUNIAMCPRuntime:
    """Safe local service layer shared by MCP tools and direct unit tests."""

    def __init__(self, *, max_events: int = 5000) -> None:
        if isinstance(max_events, bool) or not isinstance(max_events, int) or max_events < 1:
            raise ValueError("max_events_must_be_positive_integer")
        self._max_events = max_events
        self._events: list[AuditEvent] = []

    @staticmethod
    def capabilities() -> dict[str, Any]:
        return {
            "service": "CEUNIA MCP Ω2",
            "protocol": "MCP",
            "version": "0.1.0",
            "interia_schema": "ceunia.interia.opportunity.v1",
            "capabilities": [
                "observe_structured_state",
                "meta_observe",
                "evaluate_opportunity",
                "rank_providers",
                "audit_tail",
                "verify_audit_chain",
            ],
            "providers": [],
            "external_network_enabled": False,
            "external_execution_enabled": False,
            "audit_storage": "bounded_in_memory",
            "raw_payload_retention": False,
            "human_authorization_required_for_external_actions": True,
        }

    def _append(self, event_type: str, details: Mapping[str, Any]) -> AuditEvent:
        if len(self._events) >= self._max_events:
            raise RuntimeError("audit_capacity_reached_export_or_rotate_before_continuing")
        safe_details = _canonical(details)
        previous = self._events[-1].event_hash if self._events else _ZERO_HASH
        occurred_at = datetime.now(timezone.utc).isoformat()
        body = {
            "sequence": len(self._events) + 1,
            "schema_version": _SCHEMA_VERSION,
            "event_type": event_type,
            "occurred_at": occurred_at,
            "details": safe_details,
            "previous_hash": previous,
        }
        event_hash = sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        ).encode("utf-8")).hexdigest()
        event = AuditEvent(
            sequence=body["sequence"],
            schema_version=_SCHEMA_VERSION,
            event_type=event_type,
            occurred_at=occurred_at,
            details=safe_details,
            previous_hash=previous,
            event_hash=event_hash,
        )
        self._events.append(event)
        return event

    def observe(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        normalized = _canonical(payload)
        payload_hash = _digest(normalized)
        keys = sorted(str(key) for key in normalized.keys())
        event = self._append("observation", {
            "payload_sha256": payload_hash,
            "field_names": keys,
            "field_count": len(keys),
        })
        return {
            "status": "observed",
            "payload_sha256": payload_hash,
            "field_names": keys,
            "field_count": len(keys),
            "audit_sequence": event.sequence,
            "audit_event_sha256": event.event_hash,
            "raw_payload_retained": False,
        }

    def meta_observe(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        observed = self.observe(payload)
        return {
            **observed,
            "meta_observation": {
                "observation_level": 2,
                "method": "structural_hash_and_field_inventory",
                "interpretation": "metadata_only_no_semantic_or_consciousness_claim",
            },
        }

    def evaluate_opportunity(
        self,
        *,
        opportunity_id: str,
        title: str,
        evidence_count: int,
        confidence: float,
        value: float,
        effort: float,
        risk: float,
        reversible: bool = True,
    ) -> dict[str, Any]:
        candidate = OpportunityCandidate(
            opportunity_id=opportunity_id,
            title=title,
            evidence_count=evidence_count,
            confidence=confidence,
            value=value,
            effort=effort,
            risk=risk,
            reversible=reversible,
        )
        assessment = assess_opportunity(candidate)
        result = {
            "opportunity_id": assessment.opportunity_id,
            "action": assessment.action,
            "reasons": list(assessment.reasons),
            "dimensions": dict(assessment.dimensions),
            "execution_authorized": False,
            "authorization_note": "A recommendation is not permission; separate human authorization is required.",
        }
        event = self._append("opportunity_assessment", {
            "opportunity_id": assessment.opportunity_id,
            "action": assessment.action,
            "execution_authorized": False,
            "assessment_sha256": _digest(result),
        })
        result["audit_sequence"] = event.sequence
        result["audit_event_sha256"] = event.event_hash
        return result

    def audit_tail(self, *, limit: int = 20) -> dict[str, Any]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
            raise ValueError("limit_must_be_integer_between_1_and_100")
        events = [event.to_dict() for event in self._events[-limit:]]
        return {"count": len(events), "events": events, "storage": "bounded_in_memory"}

    def verify_audit_chain(self) -> dict[str, Any]:
        previous = _ZERO_HASH
        for index, event in enumerate(self._events, start=1):
            body = {
                "sequence": index,
                "schema_version": event.schema_version,
                "event_type": event.event_type,
                "occurred_at": event.occurred_at,
                "details": _canonical(event.details),
                "previous_hash": previous,
            }
            expected = sha256(json.dumps(
                body, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
            ).encode("utf-8")).hexdigest()
            if (
                event.sequence != index
                or event.previous_hash != previous
                or event.event_hash != expected
            ):
                return {"valid": False, "verified_events": index - 1, "event_count": len(self._events)}
            previous = event.event_hash
        return {"valid": True, "verified_events": len(self._events), "event_count": len(self._events)}
