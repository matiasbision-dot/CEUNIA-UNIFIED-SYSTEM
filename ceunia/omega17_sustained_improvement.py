"""Ω17: sustained-improvement statistical gate for adaptive automation.

The module is deterministic and read-only. It evaluates paired, windowed
performance differences against a declared current standard. It emits an
automation recommendation, never executes an action or changes permissions.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import comb, isfinite
from typing import Iterable, Mapping, Sequence


@dataclass(frozen=True)
class EvaluationWindow:
    window_id: str
    context_id: str
    candidate_scores: tuple[float, ...]
    standard_scores: tuple[float, ...]
    # Score direction: "higher" means larger is better; "lower" means smaller.
    direction: str = "higher"

    def __post_init__(self) -> None:
        if (not isinstance(self.window_id, str) or not self.window_id.strip()
                or not isinstance(self.context_id, str) or not self.context_id.strip()):
            raise ValueError("window_id and context_id must be non-empty strings")
        if not isinstance(self.direction, str) or self.direction not in {"higher", "lower"}:
            raise ValueError("direction must be 'higher' or 'lower'")
        if (not isinstance(self.candidate_scores, tuple) or not self.candidate_scores
                or not isinstance(self.standard_scores, tuple)
                or len(self.candidate_scores) != len(self.standard_scores)):
            raise ValueError("candidate and standard scores must be equal-length non-empty tuples")
        if any(
            isinstance(x, bool) or not isinstance(x, (int, float)) or not isfinite(float(x))
            for x in self.candidate_scores + self.standard_scores
        ):
            raise ValueError("scores must be finite numeric values")


@dataclass(frozen=True)
class WindowResult:
    window_id: str
    context_id: str
    sample_size: int
    mean_improvement: float
    first_order_probability: float
    first_order_supported: bool


@dataclass(frozen=True)
class AutomationAssessment:
    status: str
    standard_id: str
    windows_evaluated: int
    qualifying_windows: int
    second_order_probability: float
    consecutive_qualifying_windows: int
    results: tuple[WindowResult, ...]
    reasons: tuple[str, ...]
    execution_authorized: bool = False
    permissions_changed: bool = False
    autonomy_changed: bool = False


def _posterior_probability_above_half(successes: int, failures: int) -> float:
    """P(theta > .5) for Beta(1+successes, 1+failures), exactly."""
    n = successes + failures + 1
    a = successes + 1
    return sum(comb(n, j) for j in range(a)) / (2 ** n)


class SustainedImprovementGate:
    """Compare candidate with the current standard over independent windows.

    Within each window, paired score differences are converted to wins/ties/losses.
    A Beta(1,1) posterior estimates the probability that a paired observation
    is an improvement. A second Beta(1,1) layer estimates the recurrence of
    qualifying windows. Window independence is an explicit assumption and
    must be justified by the caller's evaluation design.
    """

    def __init__(
        self,
        minimum_pairs: int = 20,
        minimum_windows: int = 4,
        required_consecutive_windows: int = 3,
        first_order_threshold: float = 0.95,
        second_order_threshold: float = 0.95,
        minimum_mean_improvement: float = 0.0,
        tie_tolerance: float = 0.0,
    ) -> None:
        counts = (minimum_pairs, minimum_windows, required_consecutive_windows)
        if any(isinstance(x, bool) or not isinstance(x, int) or x < 2 for x in counts):
            raise ValueError("minimum sample and window counts must be integers of at least 2")
        if required_consecutive_windows > minimum_windows:
            raise ValueError("required_consecutive_windows cannot exceed minimum_windows")
        for value in (first_order_threshold, second_order_threshold):
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not isfinite(float(value)) or not 0.5 < value < 1):
                raise ValueError("probability thresholds must be finite and between 0.5 and 1")
        for value in (minimum_mean_improvement, tie_tolerance):
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not isfinite(float(value)) or value < 0):
                raise ValueError("improvement and tie thresholds must be finite and non-negative")
        self.minimum_pairs = minimum_pairs
        self.minimum_windows = minimum_windows
        self.required_consecutive_windows = required_consecutive_windows
        self.first_order_threshold = first_order_threshold
        self.second_order_threshold = second_order_threshold
        self.minimum_mean_improvement = minimum_mean_improvement
        self.tie_tolerance = tie_tolerance

    def evaluate(
        self,
        standard_id: str,
        windows: Iterable[EvaluationWindow],
        current_criteria: Mapping[str, bool],
    ) -> AutomationAssessment:
        if not isinstance(standard_id, str) or not standard_id.strip():
            raise ValueError("standard_id must be non-empty")
        if not isinstance(current_criteria, Mapping) or not current_criteria:
            raise ValueError("current_criteria must be supplied")
        if any(not isinstance(key, str) or not key.strip() for key in current_criteria):
            raise ValueError("current criteria keys must be non-empty strings")
        if any(not isinstance(value, bool) for value in current_criteria.values()):
            raise ValueError("current criteria values must be boolean")

        items = list(windows)
        if any(not isinstance(item, EvaluationWindow) for item in items):
            raise ValueError("windows_must_be_EvaluationWindow_instances")
        ids = [item.window_id for item in items]
        if len(ids) != len(set(ids)):
            raise ValueError("window_id values must be unique")

        results = []
        for item in items:
            diffs = [
                (c - s) if item.direction == "higher" else (s - c)
                for c, s in zip(item.candidate_scores, item.standard_scores)
            ]
            wins = sum(d > self.tie_tolerance for d in diffs)
            losses = sum(d < -self.tie_tolerance for d in diffs)
            n = wins + losses
            probability = _posterior_probability_above_half(wins, losses) if n else 0.5
            mean = sum(diffs) / len(diffs)
            supported = (
                len(diffs) >= self.minimum_pairs
                and n >= self.minimum_pairs
                and probability >= self.first_order_threshold
                and mean >= self.minimum_mean_improvement
            )
            results.append(WindowResult(
                window_id=item.window_id, context_id=item.context_id,
                sample_size=len(diffs), mean_improvement=mean,
                first_order_probability=probability,
                first_order_supported=supported,
            ))

        qualifying = sum(result.first_order_supported for result in results)
        second_order = _posterior_probability_above_half(
            qualifying, len(results) - qualifying
        ) if results else 0.5
        streak = 0
        for result in reversed(results):
            if result.first_order_supported:
                streak += 1
            else:
                break

        reasons = []
        if len(results) < self.minimum_windows:
            reasons.append("insufficient_evaluation_windows")
        if streak < self.required_consecutive_windows:
            reasons.append("sustained_improvement_not_demonstrated")
        if second_order < self.second_order_threshold:
            reasons.append("second_order_persistence_probability_below_threshold")
        failed = sorted(key for key, passed in current_criteria.items() if not passed)
        if failed:
            reasons.append("current_governance_criteria_failed:" + ",".join(failed))

        status = "AUTOMATION_CANDIDATE_REQUIRES_SEPARATE_AUTHORIZATION" if not reasons else "HOLD_NO_AUTOMATION"
        return AutomationAssessment(
            status=status, standard_id=standard_id,
            windows_evaluated=len(results), qualifying_windows=qualifying,
            second_order_probability=second_order,
            consecutive_qualifying_windows=streak,
            results=tuple(results), reasons=tuple(reasons),
        )
