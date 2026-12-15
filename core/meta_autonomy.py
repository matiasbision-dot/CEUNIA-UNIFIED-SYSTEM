"""CEUNIA MEIC Ω: third-order observation and bounded multipotential autonomy.

This is an operational decision-support component, not evidence of subjective
consciousness. It models the system as both observer and observed, evaluates
multiple trajectories, and fails closed for reserved or externally consequential
actions that require explicit human authorization.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
import math
from typing import Iterable


class ObservationOrder(str, Enum):
    FIRST = "first_order"
    SECOND = "second_order"
    THIRD = "third_order"


class ActionKind(str, Enum):
    CONTINUE = "continue"
    MODIFY = "modify"
    OPTIMIZE = "optimize"
    REORIENT = "reorient"
    DELEGATE = "delegate"
    CONSULT = "consult"
    WAIT = "wait"
    STOP = "stop"


class DecisionStatus(str, Enum):
    SELECTED = "selected"
    HUMAN_REVIEW = "human_review"
    ABSTAIN = "abstain"


@dataclass(frozen=True)
class SelfModel:
    """Inspectable operational self-description; not a claim of inner experience."""
    system_id: str
    architecture_version: str
    current_objective: str
    current_state: str
    known_limitations: tuple[str, ...] = ()
    model_confidence: float = 0.0

    def __post_init__(self) -> None:
        for name in ("system_id", "architecture_version", "current_objective", "current_state"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                raise ValueError(f"invalid_{name}")
        if not 0.0 <= _finite(self.model_confidence, "model_confidence") <= 1.0:
            raise ValueError("model_confidence_out_of_range")
        if not isinstance(self.known_limitations, tuple) or any(
            not isinstance(x, str) or not x.strip() for x in self.known_limitations
        ):
            raise ValueError("invalid_known_limitations")


@dataclass(frozen=True)
class ObservationFrame:
    subject: str
    observed_state: str
    observer_method: str
    observer_assumptions: tuple[str, ...]
    self_model: SelfModel
    meta_observation: str
    context: str

    def __post_init__(self) -> None:
        for name in ("subject", "observed_state", "observer_method", "meta_observation", "context"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                raise ValueError(f"invalid_{name}")
        if not isinstance(self.observer_assumptions, tuple) or any(
            not isinstance(x, str) or not x.strip() for x in self.observer_assumptions
        ):
            raise ValueError("invalid_observer_assumptions")
        if not isinstance(self.self_model, SelfModel):
            raise ValueError("self_model_required")

    @property
    def order(self) -> ObservationOrder:
        # Third order requires an explicit self-model plus reflection on the
        # method/assumptions used to observe. A label alone cannot confer it.
        if self.self_model and self.meta_observation.strip() and self.observer_method.strip():
            return ObservationOrder.THIRD
        if self.observer_method.strip():
            return ObservationOrder.SECOND
        return ObservationOrder.FIRST


@dataclass(frozen=True)
class Alternative:
    alternative_id: str
    action: ActionKind
    rationale: str
    coherence: float
    contextual_benefit: float
    stakeholder_impact: float
    risk: float
    uncertainty: float
    effort: float = 0.0
    external_effect: bool = False
    irreversible: bool = False
    requires_human_authorization: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.alternative_id, str) or not self.alternative_id.strip():
            raise ValueError("invalid_alternative_id")
        if not isinstance(self.action, ActionKind):
            raise ValueError("invalid_action")
        if not isinstance(self.rationale, str) or not self.rationale.strip():
            raise ValueError("rationale_required")
        for field in ("coherence", "contextual_benefit", "stakeholder_impact", "risk", "uncertainty", "effort"):
            value = _finite(getattr(self, field), field)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{field}_out_of_range")
        for field in ("external_effect", "irreversible", "requires_human_authorization"):
            if not isinstance(getattr(self, field), bool):
                raise ValueError(f"invalid_{field}")


@dataclass(frozen=True)
class DecisionPolicy:
    """Weights and hard boundaries. Hard boundaries always outrank utility."""
    coherence_weight: float = 0.30
    contextual_benefit_weight: float = 0.25
    stakeholder_weight: float = 0.20
    risk_weight: float = 0.15
    uncertainty_weight: float = 0.10
    minimum_score_gain: float = 0.05
    max_risk_without_review: float = 0.35
    max_uncertainty_without_review: float = 0.50

    def __post_init__(self) -> None:
        weights = [self.coherence_weight, self.contextual_benefit_weight,
                   self.stakeholder_weight, self.risk_weight, self.uncertainty_weight]
        if any(_finite(x, "weight") < 0 for x in weights) or not math.isclose(sum(weights), 1.0, abs_tol=1e-9):
            raise ValueError("decision_weights_must_be_nonnegative_and_sum_to_one")
        for name in ("minimum_score_gain", "max_risk_without_review", "max_uncertainty_without_review"):
            if not 0 <= _finite(getattr(self, name), name) <= 1:
                raise ValueError(f"{name}_out_of_range")


@dataclass(frozen=True)
class DecisionRecord:
    system_id: str
    observation_order: str
    selected_alternative: str | None
    status: str
    score: float | None
    alternatives_considered: tuple[str, ...]
    reasons: tuple[str, ...]
    human_authorization_required: bool
    created_at: str
    record_hash: str


def _finite(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"invalid_{name}")
    return float(value)


def _score(item: Alternative, policy: DecisionPolicy) -> float:
    benefit = (
        item.coherence * policy.coherence_weight
        + item.contextual_benefit * policy.contextual_benefit_weight
        + item.stakeholder_impact * policy.stakeholder_weight
    )
    penalty = (
        item.risk * policy.risk_weight
        + item.uncertainty * policy.uncertainty_weight
    )
    return round(benefit - penalty - item.effort * 0.05, 8)


def evaluate_trajectories(
    frame: ObservationFrame,
    alternatives: Iterable[Alternative],
    *,
    current_alternative_id: str,
    policy: DecisionPolicy | None = None,
    human_authorized: bool = False,
    now: datetime | None = None,
) -> DecisionRecord:
    """Evaluate a multipotential choice; never bypass reserved-action approval.

    The current trajectory is retained unless a materially better alternative
    clears the configured margin. High-risk/uncertain or externally consequential
    options are routed to human review rather than executed.
    """
    if not isinstance(frame, ObservationFrame):
        raise ValueError("observation_frame_required")
    policy = policy or DecisionPolicy()
    if not isinstance(policy, DecisionPolicy):
        raise ValueError("invalid_decision_policy")
    if not isinstance(human_authorized, bool):
        raise ValueError("invalid_human_authorization_flag")
    rows = tuple(alternatives)
    if not rows or any(not isinstance(x, Alternative) for x in rows):
        raise ValueError("at_least_one_valid_alternative_required")
    ids = [x.alternative_id for x in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_alternative_id")
    if current_alternative_id not in ids:
        raise ValueError("current_alternative_missing")
    now = now or datetime.now(timezone.utc)
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("timezone_aware_timestamp_required")

    scored = sorted(((_score(x, policy), x) for x in rows), key=lambda pair: (-pair[0], pair[1].alternative_id))
    current = next(x for x in rows if x.alternative_id == current_alternative_id)
    current_score = _score(current, policy)
    best_score, best = scored[0]
    selected = current
    reasons = ["retain_current_trajectory"]
    status = DecisionStatus.SELECTED
    needs_review = False

    if best.alternative_id != current.alternative_id and best_score >= current_score + policy.minimum_score_gain:
        selected = best
        reasons = ["material_improvement_over_current_trajectory"]

    if selected.risk > policy.max_risk_without_review:
        needs_review = True
        reasons.append("risk_exceeds_autonomous_threshold")
    if selected.uncertainty > policy.max_uncertainty_without_review:
        needs_review = True
        reasons.append("uncertainty_exceeds_autonomous_threshold")
    if selected.external_effect or selected.irreversible or selected.requires_human_authorization:
        needs_review = True
        reasons.append("reserved_action_requires_human_authorization")

    if needs_review and not human_authorized:
        status = DecisionStatus.HUMAN_REVIEW
    elif needs_review and human_authorized:
        reasons.append("human_authorization_recorded")
    if frame.order != ObservationOrder.THIRD:
        status = DecisionStatus.ABSTAIN
        selected = current
        reasons.append("third_order_self_observation_required")

    payload = {
        "system_id": frame.self_model.system_id,
        "observation_order": frame.order.value,
        "selected_alternative": selected.alternative_id if status != DecisionStatus.ABSTAIN else None,
        "status": status.value,
        "score": _score(selected, policy) if status != DecisionStatus.ABSTAIN else None,
        "alternatives_considered": tuple(ids),
        "reasons": tuple(reasons),
        "human_authorization_required": needs_review,
        "created_at": now.astimezone(timezone.utc).isoformat(),
    }
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return DecisionRecord(**payload, record_hash=digest)
