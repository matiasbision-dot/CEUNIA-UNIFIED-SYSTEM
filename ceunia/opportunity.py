"""Deterministic, local INTER-IA opportunity evaluation prototype.

This module produces recommendations only. It never executes external actions.
The "act" decision means recommend proceeding to a separate authorization step;
it is not permission, execution, or an instruction to an external system.
All inputs are explicit and suitable for synthetic, reproducible tests.
"""
from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType
from typing import Literal, Mapping

PAAction = Literal["act", "wait", "ask", "abstain"]


@dataclass(frozen=True)
class OpportunityCandidate:
    opportunity_id: str
    title: str
    evidence_count: int
    confidence: float
    value: float
    effort: float
    risk: float
    reversible: bool = True


@dataclass(frozen=True)
class OpportunityAssessment:
    opportunity_id: str
    action: PAAction
    reasons: tuple[str, ...]
    dimensions: Mapping[str, float]
    execution_authorized: bool = False


def _bounded_number(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    if not isfinite(value) or not 0 <= value <= 5:
        raise ValueError(f"{name} must be finite and between 0 and 5")


def assess_opportunity(candidate: OpportunityCandidate) -> OpportunityAssessment:
    """Assess a candidate; 'act' only recommends a separate authorization review."""
    if not isinstance(candidate, OpportunityCandidate):
        raise ValueError("candidate must be an OpportunityCandidate")
    if not isinstance(candidate.opportunity_id, str) or not candidate.opportunity_id.strip():
        raise ValueError("opportunity_id must be a non-empty string")
    if not isinstance(candidate.title, str) or not candidate.title.strip():
        raise ValueError("title must be a non-empty string")
    if isinstance(candidate.evidence_count, bool) or not isinstance(candidate.evidence_count, int):
        raise ValueError("evidence_count must be an integer")
    if candidate.evidence_count < 0:
        raise ValueError("evidence_count cannot be negative")
    if isinstance(candidate.confidence, bool) or not isinstance(candidate.confidence, (int, float)):
        raise ValueError("confidence must be numeric")
    if not isfinite(candidate.confidence) or not 0 <= candidate.confidence <= 1:
        raise ValueError("confidence must be finite and between 0 and 1")
    _bounded_number("value", candidate.value)
    _bounded_number("effort", candidate.effort)
    _bounded_number("risk", candidate.risk)
    if not isinstance(candidate.reversible, bool):
        raise ValueError("reversible must be boolean")

    reasons: list[str] = []
    if candidate.evidence_count == 0:
        action: PAAction = "ask"
        reasons.append("missing_evidence")
    elif candidate.risk >= 4.5 or (candidate.risk >= 3.5 and not candidate.reversible):
        action = "abstain"
        reasons.append("risk_gate_blocked")
    elif candidate.confidence < 0.45:
        action = "ask"
        reasons.append("confidence_too_low")
    elif candidate.confidence < 0.75 or candidate.risk > 2.5:
        action = "wait"
        if candidate.confidence < 0.75:
            reasons.append("confidence_needs_strengthening")
        if candidate.risk > 2.5:
            reasons.append("risk_needs_mitigation")
    elif not candidate.reversible:
        action = "wait"
        reasons.append("irreversible_action_requires_human_review")
    else:
        action = "act"
        reasons.append("evidence_and_safety_gates_satisfied_reauthorization_required")

    dimensions = MappingProxyType({
        "value": float(candidate.value),
        "effort": float(candidate.effort),
        "risk": float(candidate.risk),
        "confidence": float(candidate.confidence),
        "evidence_count": float(candidate.evidence_count),
        "reversible": 1.0 if candidate.reversible else 0.0,
    })
    return OpportunityAssessment(
        opportunity_id=candidate.opportunity_id,
        action=action,
        reasons=tuple(reasons),
        dimensions=dimensions,
        execution_authorized=False,
    )
