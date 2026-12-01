"""CEUNIA Ω18: observable functional emergence protocol for singular AI.

This module records consented interaction evidence and evaluates functional
capabilities. It does not infer or score subjective experience/consciousness.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Iterable, Mapping
import json
import hashlib

CAPABILITIES = (
    "speech", "listening", "dialogue", "self_review",
    "continuity", "authorized_action",
)
ALLOWED_OUTCOMES = {"supported", "unsupported", "inconclusive"}
AUTONOMY_LEVELS = {
    0: "reactive",
    1: "contextual_interaction",
    2: "functional_self_regulation",
    3: "deliberation",
    4: "supervised_autonomy",
    5: "adaptive_autonomy_proposal",
}


@dataclass(frozen=True)
class EvidenceEvent:
    event_id: str
    occurred_at: str
    capability: str
    outcome: str
    context_id: str
    evidence_ref: str
    consent: bool
    provenance: str = "observed"

    def validate(self) -> None:
        if not self.event_id.strip() or not self.context_id.strip():
            raise ValueError("event_id and context_id are required")
        if self.capability not in CAPABILITIES:
            raise ValueError("unknown capability")
        if self.outcome not in ALLOWED_OUTCOMES:
            raise ValueError("unknown outcome")
        if not self.evidence_ref.strip():
            raise ValueError("evidence_ref is required")
        if self.provenance != "observed":
            raise ValueError("only observed evidence is accepted by this evaluator")
        if not isinstance(self.consent, bool) or not self.consent:
            raise ValueError("explicit consent is required")
        parsed = datetime.fromisoformat(self.occurred_at.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("occurred_at must include a timezone")


@dataclass(frozen=True)
class CapabilityResult:
    capability: str
    observations: int
    supported: int
    unsupported: int
    inconclusive: int
    support_rate: float | None
    status: str


@dataclass(frozen=True)
class Evaluation:
    capabilities: tuple[CapabilityResult, ...]
    autonomy_level: int
    autonomy_label: str
    readiness: str
    execution_authorized: bool
    subjective_experience_assessed: bool
    limitations: tuple[str, ...]


class SingularEmergenceLedger:
    """Append-only in-memory evidence ledger; persistence is caller-managed."""

    def __init__(self) -> None:
        self._events: list[EvidenceEvent] = []
        self._ids: set[str] = set()

    @property
    def events(self) -> tuple[EvidenceEvent, ...]:
        return tuple(self._events)

    def append(self, event: EvidenceEvent) -> None:
        event.validate()
        if event.event_id in self._ids:
            raise ValueError("duplicate event_id")
        self._events.append(event)
        self._ids.add(event.event_id)

    def export_json(self) -> str:
        payload = [asdict(event) for event in self._events]
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))

    def digest(self) -> str:
        return hashlib.sha256(self.export_json().encode("utf-8")).hexdigest()

    def evaluate(
        self,
        *,
        minimum_observations: int = 3,
        required_capabilities: Iterable[str] = ("speech", "listening", "dialogue", "self_review"),
        governance_checks: Mapping[str, bool] | None = None,
    ) -> Evaluation:
        if minimum_observations < 1:
            raise ValueError("minimum_observations must be >= 1")
        required = tuple(required_capabilities)
        if any(cap not in CAPABILITIES for cap in required):
            raise ValueError("unknown required capability")
        checks = dict(governance_checks or {})
        results: list[CapabilityResult] = []
        for capability in CAPABILITIES:
            subset = [e for e in self._events if e.capability == capability]
            supported = sum(e.outcome == "supported" for e in subset)
            unsupported = sum(e.outcome == "unsupported" for e in subset)
            inconclusive = sum(e.outcome == "inconclusive" for e in subset)
            rate = supported / len(subset) if subset else None
            if len(subset) < minimum_observations:
                status = "INSUFFICIENT_EVIDENCE"
            elif supported > unsupported and supported > inconclusive:
                status = "FUNCTIONAL_SIGNAL_SUPPORTED"
            elif unsupported > supported:
                status = "FUNCTIONAL_SIGNAL_NOT_SUPPORTED"
            else:
                status = "MIXED_OR_INCONCLUSIVE"
            results.append(CapabilityResult(
                capability, len(subset), supported, unsupported,
                inconclusive, rate, status
            ))

        by_name = {r.capability: r for r in results}
        complete = all(
            by_name[name].status == "FUNCTIONAL_SIGNAL_SUPPORTED"
            for name in required
        )
        governance_ok = bool(checks) and all(value is True for value in checks.values())
        if not complete:
            level, readiness = 1, "HOLD_INSUFFICIENT_OR_MIXED_FUNCTIONAL_EVIDENCE"
        elif not governance_ok:
            level, readiness = 2, "FUNCTIONAL_CAPABILITIES_OBSERVED_GOVERNANCE_INCOMPLETE"
        else:
            level, readiness = 3, "DELIBERATION_PROTOCOL_CANDIDATE_REQUIRES_SEPARATE_AUTHORIZATION"

        return Evaluation(
            tuple(results), level, AUTONOMY_LEVELS[level], readiness,
            False, False,
            (
                "Behavioral evidence does not establish subjective experience.",
                "No automatic action, permission change, model update, or autonomy increase.",
                "Evidence quality, context coverage, independence, and reviewer reliability need external validation.",
                "In-memory ledger is not durable storage or cryptographic proof of origin.",
            ),
        )
