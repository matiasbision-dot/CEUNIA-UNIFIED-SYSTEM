"""Conservative decision gate for drift signals. It never executes actions."""
from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class DriftDecisionPolicy:
    confirmation_count: int = 2
    uncertainty_fraction: float = 0.8

    def __post_init__(self):
        if isinstance(self.confirmation_count, bool) or not isinstance(self.confirmation_count, int) or self.confirmation_count < 1:
            raise ValueError("confirmation_count_must_be_positive_integer")
        value = self.uncertainty_fraction
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 < value <= 1:
            raise ValueError("uncertainty_fraction_must_be_in_(0,1]")


class DriftDecisionGate:
    """Require repeated drift signals; otherwise hold or continue observing."""
    def __init__(self, *, policy: DriftDecisionPolicy = DriftDecisionPolicy()):
        if not isinstance(policy, DriftDecisionPolicy):
            raise ValueError("policy_must_be_DriftDecisionPolicy")
        self.policy = policy
        self._consecutive_positive = 0

    @property
    def consecutive_positive(self) -> int:
        return self._consecutive_positive

    def evaluate(self, signal: dict[str, Any], *, absolute_threshold: float, relative_threshold: float) -> dict[str, Any]:
        if not isinstance(signal, dict) or not isinstance(signal.get("drift_detected"), bool):
            raise ValueError("signal_must_include_boolean_drift_detected")
        for name, value in (("absolute_threshold", absolute_threshold), ("relative_threshold", relative_threshold)):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(f"{name}_must_be_finite_nonnegative_number")
        detected = signal["drift_detected"]
        absolute_increase = signal.get("absolute_increase")
        relative_increase = signal.get("relative_increase")
        if detected:
            self._consecutive_positive += 1
        else:
            self._consecutive_positive = 0

        if self._consecutive_positive >= self.policy.confirmation_count:
            state = "CONFIRMED_SIGNAL_REQUIRES_HUMAN_REVIEW"
            recommendation = "PAUSE_AND_REQUEST_HUMAN_REVIEW"
        elif detected:
            state = "PENDING_CONFIRMATION"
            recommendation = "HOLD_AND_OBSERVE_NO_AUTOMATIC_ACTION"
        else:
            near_absolute = (
                isinstance(absolute_increase, (int, float))
                and not isinstance(absolute_increase, bool)
                and math.isfinite(absolute_increase)
                and absolute_threshold > 0
                and absolute_increase >= self.policy.uncertainty_fraction * absolute_threshold
            )
            near_relative = (
                isinstance(relative_increase, (int, float))
                and not isinstance(relative_increase, bool)
                and math.isfinite(relative_increase)
                and relative_threshold > 0
                and relative_increase >= self.policy.uncertainty_fraction * relative_threshold
            )
            if near_absolute or near_relative:
                state = "UNCERTAIN_HOLD"
                recommendation = "HOLD_AND_GATHER_MORE_OBSERVATIONS"
            else:
                state = "NO_ACTIONABLE_SIGNAL"
                recommendation = "CONTINUE_MONITORING_WITHIN_EXISTING_PERMISSION"

        return {
            "state": state,
            "consecutive_positive_signals": self._consecutive_positive,
            "confirmation_count_required": self.policy.confirmation_count,
            "recommendation": recommendation,
            "execution": "NOT_EXECUTED",
            "model_updated": False,
            "permission_change": "NONE",
            "autonomy_change": "NONE",
            "evidence_status": "DECISION_GATE_LOGIC_ONLY_REQUIRES_CASE_SPECIFIC_VALIDATION",
        }
