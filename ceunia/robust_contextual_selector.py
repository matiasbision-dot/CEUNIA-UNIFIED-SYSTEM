"""Robust context-level selector for CEUNIA Potercia/MetaPotercia.

Consumes independently computed, paired OOS summaries across seeds. It does
not calculate confidence intervals from raw observations or execute actions.
Selection is conservative: the lower confidence bound must clear the gain
threshold and improvement must be sufficiently consistent across seeds.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
import math
from typing import Iterable

class RobustRecommendation(str, Enum):
    KEEP_BASELINE = "keep_baseline"
    SELECT_CANDIDATE = "select_candidate"
    WAIT_FOR_EVIDENCE = "wait_for_evidence"

@dataclass(frozen=True)
class ContextCandidateSummary:
    name: str
    context: str
    seed_count: int
    sample_count: int
    mean_relative_gain: float
    ci_lower: float
    ci_upper: float
    ci_confidence: float
    positive_seed_fraction: float
    incremental_cost: float
    risk: float
    inertia: float
    evidence_refs: tuple[str, ...]

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip(): raise ValueError("candidate_name_required")
        if not isinstance(self.context, str) or not self.context.strip(): raise ValueError("context_required")
        for field in ("seed_count", "sample_count"):
            value = getattr(self, field)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0: raise ValueError(field + "_must_be_nonnegative_integer")
        for field in ("mean_relative_gain", "ci_lower", "ci_upper", "ci_confidence", "positive_seed_fraction", "incremental_cost", "risk", "inertia"):
            value = getattr(self, field)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)): raise ValueError(field + "_must_be_finite")
        if self.ci_lower > self.ci_upper: raise ValueError("ci_lower_must_not_exceed_ci_upper")
        if self.ci_confidence != 0.95: raise ValueError("ci_confidence_must_be_0_95")
        if not self.evidence_refs: raise ValueError("at_least_one_evidence_ref_required")
        if not 0 <= self.positive_seed_fraction <= 1: raise ValueError("positive_seed_fraction_must_be_between_0_and_1")
        if self.incremental_cost < 0: raise ValueError("incremental_cost_must_be_nonnegative")
        for field in ("risk", "inertia"):
            if not 0 <= getattr(self, field) <= 1: raise ValueError(field + "_must_be_between_0_and_1")
        if any(not isinstance(ref, str) or not ref.strip() for ref in self.evidence_refs): raise ValueError("evidence_refs_must_be_nonempty_strings")

@dataclass(frozen=True)
class RobustSelectorPolicy:
    min_seeds: int = 30
    min_samples: int = 100
    min_mean_gain: float = 0.01
    min_ci_lower_gain: float = 0.01
    min_positive_seed_fraction: float = 0.60
    max_incremental_cost: float = 0.25
    max_risk: float = 0.25
    max_inertia: float = 0.75

    def __post_init__(self):
        for field in ("min_seeds", "min_samples"):
            value = getattr(self, field)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1: raise ValueError(field + "_must_be_positive_integer")
        for field in ("min_mean_gain", "min_ci_lower_gain", "min_positive_seed_fraction"):
            value = getattr(self, field)
            if not math.isfinite(float(value)) or not 0 <= value <= 1: raise ValueError(field + "_must_be_between_0_and_1")
        if not math.isfinite(float(self.max_incremental_cost)) or self.max_incremental_cost < 0: raise ValueError("max_incremental_cost_must_be_nonnegative")
        for field in ("max_risk", "max_inertia"):
            value = getattr(self, field)
            if not math.isfinite(float(value)) or not 0 <= value <= 1: raise ValueError(field + "_must_be_between_0_and_1")

@dataclass(frozen=True)
class RobustSelection:
    recommendation: RobustRecommendation
    candidate_name: str
    context: str
    conservative_gain: float | None
    reasons: tuple[str, ...]
    evidence_refs: tuple[str, ...]
    authorization_status: str = "not_granted"
    execution_status: str = "not_executed"

def select_robust_configuration(candidates: Iterable[ContextCandidateSummary], *, context: str, policy: RobustSelectorPolicy = RobustSelectorPolicy()) -> RobustSelection:
    """Select only a context-matched candidate clearing every robustness gate."""
    if not isinstance(context, str) or not context.strip(): raise ValueError("context_required")
    items = tuple(candidates)
    if any(not isinstance(item, ContextCandidateSummary) for item in items): raise ValueError("candidates_must_be_context_candidate_summaries")
    matching = [item for item in items if item.context == context]
    if not matching:
        return RobustSelection(RobustRecommendation.WAIT_FOR_EVIDENCE, "baseline", context, None, ("no_candidate_evidence_for_context",), ())
    eligible, rejected = [], set()
    for item in matching:
        checks = (
            (item.seed_count >= policy.min_seeds, "insufficient_independent_seeds"),
            (item.sample_count >= policy.min_samples, "insufficient_oos_samples"),
            (item.mean_relative_gain >= policy.min_mean_gain, "mean_gain_below_threshold"),
            (item.ci_lower > policy.min_ci_lower_gain, "confidence_lower_bound_not_above_threshold"),
            (item.positive_seed_fraction >= policy.min_positive_seed_fraction, "improvement_not_consistent_across_seeds"),
            (item.incremental_cost <= policy.max_incremental_cost, "incremental_cost_above_limit"),
            (item.risk <= policy.max_risk, "risk_above_limit"),
            (item.inertia <= policy.max_inertia, "inertia_above_limit"),
        )
        failed = [reason for passed, reason in checks if not passed]
        if failed: rejected.update(failed)
        else: eligible.append(item)
    if not eligible:
        return RobustSelection(RobustRecommendation.KEEP_BASELINE, "baseline", context, 0.0, tuple(sorted(rejected)) or ("no_candidate_cleared_all_guardrails",), tuple(ref for item in matching for ref in item.evidence_refs))
    winner = max(eligible, key=lambda item: (item.ci_lower, item.positive_seed_fraction, item.mean_relative_gain, -item.incremental_cost, item.name))
    return RobustSelection(RobustRecommendation.SELECT_CANDIDATE, winner.name, context, winner.ci_lower,
        ("context_matched", "independent_seed_floor_met", "oos_sample_floor_met", "mean_gain_threshold_met",
         "confidence_lower_bound_cleared", "cross_seed_consistency_met", "cost_risk_and_inertia_within_limits"),
        winner.evidence_refs)
