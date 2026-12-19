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
        for name, value in (
            ("event_id", self.event_id), ("context_id", self.context_id),
            ("evidence_ref", self.evidence_ref),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        if not isinstance(self.capability, str) or self.capability not in CAPABILITIES:
            raise ValueError("unknown capability")
        if not isinstance(self.outcome, str) or self.outcome not in ALLOWED_OUTCOMES:
            raise ValueError("unknown outcome")
        if not isinstance(self.provenance, str) or self.provenance != "observed":
            raise ValueError("only observed evidence is accepted by this evaluator")
        if not isinstance(self.consent, bool) or not self.consent:
            raise ValueError("explicit consent is required")
        if not isinstance(self.occurred_at, str):
            raise ValueError("occurred_at must be an ISO timestamp string")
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
    autonomy_changed: bool = False


class SingularEmergenceLedger:
    """Append-only in-memory evidence ledger; persistence is caller-managed."""

    def __init__(self) -> None:
        self._events: list[EvidenceEvent] = []
        self._ids: set[str] = set()

    @property
    def events(self) -> tuple[EvidenceEvent, ...]:
        return tuple(self._events)

    def append(self, event: EvidenceEvent) -> None:
        if not isinstance(event, EvidenceEvent):
            raise ValueError("event_must_be_EvidenceEvent")
        event.validate()
        if event.event_id in self._ids:
            raise ValueError("duplicate event_id")
        self._events.append(event)
        self._ids.add(event.event_id)

    def export_json(self) -> str:
        payload = [asdict(event) for event in self._events]
        return json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)

    def digest(self) -> str:
        return hashlib.sha256(self.export_json().encode("utf-8")).hexdigest()

    def evaluate(
        self,
        *,
        minimum_observations: int = 3,
        required_capabilities: Iterable[str] = ("speech", "listening", "dialogue", "self_review"),
        governance_checks: Mapping[str, bool] | None = None,
    ) -> Evaluation:
        if (isinstance(minimum_observations, bool)
                or not isinstance(minimum_observations, int)
                or minimum_observations < 1):
            raise ValueError("minimum_observations must be a positive integer")
        if isinstance(required_capabilities, (str, bytes)):
            raise ValueError("required_capabilities_must_be_iterable_of_names")
        try:
            required = tuple(required_capabilities)
        except TypeError as exc:
            raise ValueError("required_capabilities_must_be_iterable_of_names") from exc
        if (not required or any(not isinstance(cap, str) or cap not in CAPABILITIES for cap in required)
                or len(set(required)) != len(required)):
            raise ValueError("required_capabilities must be unique known names")
        if governance_checks is None:
            checks = {}
        elif not isinstance(governance_checks, Mapping):
            raise ValueError("governance_checks_must_be_mapping")
        else:
            if any(not isinstance(k, str) or not k.strip() for k in governance_checks):
                raise ValueError("governance_check_names_must_be_nonempty_strings")
            if any(not isinstance(v, bool) for v in governance_checks.values()):
                raise ValueError("governance_check_values_must_be_boolean")
            checks = dict(governance_checks)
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
