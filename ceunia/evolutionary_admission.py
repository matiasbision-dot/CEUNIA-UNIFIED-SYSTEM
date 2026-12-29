"""Evidence-gated admission of proposed evolutionary improvements.

This is a deterministic screening gate, not a truth oracle or an autonomous
promotion mechanism. Missing evidence keeps a proposal on hold; it is never
silently deleted or promoted.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math
from typing import Iterable


class AdmissionState(str, Enum):
    HOLD = "HOLD"
    EXPERIMENTAL_ONLY = "EXPERIMENTAL_ONLY"
    READY_FOR_REVIEW = "READY_FOR_REVIEW"
    QUARANTINED = "QUARANTINED"
    REJECTED = "REJECTED"
    ADOPTED = "ADOPTED"
    DEPRECATED = "DEPRECATED"


class EvidenceKind(str, Enum):
    OBSERVED = "OBSERVED"
    SIMULATED = "SIMULATED"
    TEST = "TEST"
    EXTERNAL = "EXTERNAL"
    ASSERTION = "ASSERTION"


@dataclass(frozen=True)
class ImprovementProposal:
    proposal_id: str
    description: str
    intended_benefit: str
    evidence_kind: EvidenceKind
    evidence_refs: tuple[str, ...]
    baseline_ref: str
    success_metric: str
    measured_delta: float | None
    reproducible: bool
    cost_estimate: str
    risk_review_ref: str
    scope: str
    known_limitations: tuple[str, ...] = ()


@dataclass(frozen=True)
class AdmissionAssessment:
    proposal_id: str
    state: AdmissionState
    reasons: tuple[str, ...]
    promotion_authorized: bool = False
    execution_authorized: bool = False


def assess_improvement(proposal: ImprovementProposal) -> AdmissionAssessment:
    """Screen one proposal; a human approval and separate adoption remain required."""
    if not isinstance(proposal, ImprovementProposal):
        raise TypeError("proposal_must_be_ImprovementProposal")
    for name in ("proposal_id", "description", "intended_benefit", "baseline_ref",
                 "success_metric", "cost_estimate", "risk_review_ref", "scope"):
        value = getattr(proposal, name)
        if not isinstance(value, str):
            raise ValueError(f"{name}_must_be_string")
    for name in ("proposal_id", "description", "intended_benefit", "scope"):
        if not getattr(proposal, name).strip():
            raise ValueError(f"{name}_required")
    if not isinstance(proposal.reproducible, bool):
        raise ValueError("reproducible_must_be_bool")
    if not isinstance(proposal.evidence_kind, EvidenceKind):
        raise ValueError("evidence_kind_must_be_enum")
    if not isinstance(proposal.evidence_refs, tuple) or any(
        not isinstance(ref, str) or not ref.strip() for ref in proposal.evidence_refs
    ):
        raise ValueError("evidence_refs_must_be_tuple_of_nonempty_strings")
    if not isinstance(proposal.known_limitations, tuple) or any(
        not isinstance(item, str) or not item.strip() for item in proposal.known_limitations
    ):
        raise ValueError("known_limitations_must_be_tuple_of_nonempty_strings")
    if proposal.measured_delta is not None and (
        isinstance(proposal.measured_delta, bool)
        or not isinstance(proposal.measured_delta, (int, float))
    ):
        raise ValueError("measured_delta_must_be_numeric_or_none")
    if proposal.measured_delta is not None and not math.isfinite(proposal.measured_delta):
        raise ValueError("measured_delta_must_be_finite")

    reasons: list[str] = []
    if proposal.evidence_kind is EvidenceKind.ASSERTION:
        return AdmissionAssessment(
            proposal.proposal_id, AdmissionState.QUARANTINED,
            ("assertion_without_admissible_evidence",),
        )
    if proposal.evidence_kind is EvidenceKind.SIMULATED:
        return AdmissionAssessment(
            proposal.proposal_id, AdmissionState.EXPERIMENTAL_ONLY,
            ("simulation_is_not_real_world_validation",),
        )
    if not proposal.evidence_refs:
        reasons.append("missing_evidence_references")
    if not proposal.baseline_ref.strip():
        reasons.append("missing_comparison_baseline")
    if not proposal.success_metric.strip():
        reasons.append("missing_predeclared_success_metric")
    if proposal.measured_delta is None:
        reasons.append("missing_measured_delta")
    if not proposal.reproducible:
        reasons.append("reproducibility_not_demonstrated")
    if proposal.cost_estimate.strip().lower() in {"unknown", "tbd", "n/a"}:
        reasons.append("cost_or_resource_impact_unknown")
    if not proposal.risk_review_ref.strip():
        reasons.append("risk_review_missing")
    if not proposal.known_limitations:
        reasons.append("limitations_not_documented")
    if reasons:
        return AdmissionAssessment(proposal.proposal_id, AdmissionState.HOLD, tuple(reasons))
    return AdmissionAssessment(
        proposal.proposal_id, AdmissionState.READY_FOR_REVIEW,
        ("evidence_gate_passed_human_review_still_required",),
    )


def assess_batch(proposals: Iterable[ImprovementProposal]) -> tuple[AdmissionAssessment, ...]:
    """Stable batch screening; duplicate proposal IDs are rejected."""
    items = tuple(proposals)
    ids = [item.proposal_id for item in items]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_proposal_id")
    return tuple(assess_improvement(item) for item in items)
