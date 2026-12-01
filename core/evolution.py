"""
CEUNIA Evolution Engine.

The legacy recommendation interface is preserved. Evidence-gated trial
assessment is deliberately separate: it can recommend human review, but it
never activates a policy or deploys a candidate.
"""
from dataclasses import dataclass
from datetime import datetime
import math


@dataclass(frozen=True)
class TrialObservation:
    event_id: str
    outcome: str
    latency: float
    cost: float
    evidence: str
    occurred_at: datetime
    sandbox: bool = False

    def __post_init__(self):
        if not isinstance(self.event_id, str) or not self.event_id.strip():
            raise ValueError("invalid_event_id")
        if self.outcome not in {"resolved", "not_resolved"}:
            raise ValueError("invalid_outcome")
        for field_name, value in (("latency", self.latency), ("cost", self.cost)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"invalid_{field_name}")
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"invalid_{field_name}")
        if not isinstance(self.evidence, str) or not self.evidence.strip():
            raise ValueError("missing_evidence")
        if not isinstance(self.occurred_at, datetime):
            raise ValueError("invalid_occurred_at")
        if self.occurred_at.tzinfo is None or self.occurred_at.utcoffset() is None:
            raise ValueError("occurred_at_must_be_timezone_aware")
        if not isinstance(self.sandbox, bool):
            raise ValueError("invalid_sandbox_flag")


@dataclass(frozen=True)
class ImprovementAssessment:
    eligible: bool
    decision: str
    resolved_rate_delta: float
    baseline_resolved_rate: float
    candidate_resolved_rate: float
    reasons: tuple[str, ...]


def _validate_batch(rows, label, minimum_sample):
    if not isinstance(rows, (list, tuple)):
        raise ValueError(f"{label}_must_be_a_sequence")
    if len(rows) < minimum_sample:
        return ["insufficient_sample"]
    if any(not isinstance(row, TrialObservation) for row in rows):
        raise ValueError("invalid_trial_observation")
    ids = [row.event_id for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_event_id")
    return []


def assess_improvement(*, baseline, candidate, minimum_sample=30,
                       require_production_evidence=True):
    """Assess a candidate without autonomously deploying it.

    Production evidence must be explicitly marked as verified_production.
    Exploratory fixtures can be assessed only when production evidence is
    not required.
    """
    if (isinstance(minimum_sample, bool) or
            not isinstance(minimum_sample, int) or minimum_sample < 1):
        raise ValueError("invalid_minimum_sample")
    if not isinstance(require_production_evidence, bool):
        raise ValueError("invalid_production_evidence_requirement")

    reasons = []
    reasons.extend(_validate_batch(baseline, "baseline", minimum_sample))
    reasons.extend(_validate_batch(candidate, "candidate", minimum_sample))
    if reasons:
        return ImprovementAssessment(False, "HOLD", 0.0, 0.0, 0.0,
                                     tuple(dict.fromkeys(reasons)))

    baseline_rate = sum(row.outcome == "resolved" for row in baseline) / len(baseline)
    candidate_rate = sum(row.outcome == "resolved" for row in candidate) / len(candidate)
    delta = candidate_rate - baseline_rate

    if delta <= 0:
        reasons.append("resolution_rate_regression" if delta < 0
                       else "no_measured_resolution_improvement")

    if require_production_evidence:
        all_rows = tuple(baseline) + tuple(candidate)
        if any(row.sandbox for row in all_rows):
            reasons.append("sandbox_evidence_not_eligible_for_production_decision")
        if any(row.evidence != "verified_production" for row in all_rows):
            reasons.append("production_evidence_not_verified")

    eligible = not reasons
    return ImprovementAssessment(
        eligible=eligible,
        decision="ELIGIBLE_FOR_HUMAN_REVIEW" if eligible else "HOLD",
        resolved_rate_delta=delta,
        baseline_resolved_rate=baseline_rate,
        candidate_resolved_rate=candidate_rate,
        reasons=tuple(reasons),
    )


class CEUNIAEvolution:
    def __init__(self):
        self.version = "1.0"
        self.adaptations = []

    def evaluate(self, meta_report):
        """Generate evolution recommendations from the meta observer."""
        trend = meta_report.get("trend", "stable")
        if trend == "stable":
            recommendation = "Maintain current policies."
        elif trend == "moderate":
            recommendation = "Review routing strategy and validation thresholds."
        else:
            recommendation = "Trigger evolutionary adaptation and policy revision."
        adaptation = {"trend": trend, "recommendation": recommendation}
        self.adaptations.append(adaptation)
        return adaptation

    def history(self):
        return self.adaptations


def evolve(observation, validation):
    """CEUNIA MVP evolution interface."""
    engine = CEUNIAEvolution()
    meta_report = {"trend": "stable", "validation": validation}
    return engine.evaluate(meta_report)
