"""CEUNIA Temporal Dual Operator: retrospective time + prospective possibility.

The operator is intentionally explicit:
  backward reconstruction: x[t-2] = x[t] - x[t-1]
  forward possibility:     x[t+1] = x[t] - (-x[t-1]) = x[t] + x[t-1]

It records predictions and scores them only after the next observation arrives.
It does not claim that every real-world series follows this recurrence.
"""
from dataclasses import dataclass, asdict
from math import isfinite
from typing import Any, Dict, List, Optional


@dataclass
class TemporalRecord:
    index: int
    previous: float
    present: float
    retrospective_reconstruction: float
    prospective_prediction: float
    persistence_prediction: float
    linear_prediction: float
    actual_next: Optional[float] = None
    ceunia_abs_error: Optional[float] = None
    persistence_abs_error: Optional[float] = None
    linear_abs_error: Optional[float] = None


class TemporalDualOperator:
    """Observe, meta-observe, predict, then learn from revealed outcomes."""

    def __init__(self, history: Optional[List[float]] = None):
        self.history = []
        self.records: List[TemporalRecord] = []
        self.append_history(history or [])

    def append_history(self, values):
        for value in values:
            value = float(value)
            if not isfinite(value):
                raise ValueError("All observations must be finite numbers.")
            self.history.append(value)

    def observe_and_predict(self) -> Dict[str, Any]:
        if len(self.history) < 2:
            raise ValueError("At least two observations are required.")
        previous, present = self.history[-2], self.history[-1]
        backward = present - previous
        forward = present - (-previous)
        persistence = present
        linear = present + (present - previous)
        record = TemporalRecord(
            index=len(self.history) - 1,
            previous=previous,
            present=present,
            retrospective_reconstruction=backward,
            prospective_prediction=forward,
            persistence_prediction=persistence,
            linear_prediction=linear,
        )
        self.records.append(record)
        return {
            "index": record.index,
            "past": {
                "previous_observation": previous,
                "present_observation": present,
                "reconstructed_previous_state": backward,
                "formula": "present - previous",
            },
            "present_meta_observation": {
                "observed_pair": [previous, present],
                "difference": present - previous,
                "sign_reflection": -previous,
            },
            "future": {
                "ceunia_candidate": forward,
                "formula": "present - (-previous) = present + previous",
                "persistence_baseline": persistence,
                "linear_extrapolation_baseline": linear,
            },
            "status": "PREDICTION_RECORDED_PENDING_OUTCOME",
        }

    def reveal(self, actual_next: float) -> Dict[str, Any]:
        if not self.records:
            raise ValueError("Call observe_and_predict() before reveal().")
        actual_next = float(actual_next)
        if not isfinite(actual_next):
            raise ValueError("The revealed observation must be finite.")
        record = self.records[-1]
        if record.actual_next is not None:
            raise ValueError("This prediction already has an outcome.")
        record.actual_next = actual_next
        record.ceunia_abs_error = abs(actual_next - record.prospective_prediction)
        record.persistence_abs_error = abs(actual_next - record.persistence_prediction)
        record.linear_abs_error = abs(actual_next - record.linear_prediction)
        self.history.append(actual_next)
        return {
            "actual": actual_next,
            "absolute_errors": {
                "ceunia": record.ceunia_abs_error,
                "persistence": record.persistence_abs_error,
                "linear": record.linear_abs_error,
            },
            "winner": min(
                {
                    "ceunia": record.ceunia_abs_error,
                    "persistence": record.persistence_abs_error,
                    "linear": record.linear_abs_error,
                },
                key=lambda k: {
                    "ceunia": record.ceunia_abs_error,
                    "persistence": record.persistence_abs_error,
                    "linear": record.linear_abs_error,
                }[k],
            ),
        }

    def scorecard(self) -> Dict[str, Any]:
        completed = [r for r in self.records if r.actual_next is not None]
        if not completed:
            return {"n": 0, "status": "NO_REVEALED_OUTCOMES"}
        def mae(field):
            return sum(getattr(r, field) for r in completed) / len(completed)
        scores = {
            "ceunia": mae("ceunia_abs_error"),
            "persistence": mae("persistence_abs_error"),
            "linear": mae("linear_abs_error"),
        }
        best = min(scores, key=scores.get)
        return {
            "n": len(completed),
            "mae": scores,
            "best_model": best,
            "ceunia_vs_persistence_improvement_pct": (
                100 * (scores["persistence"] - scores["ceunia"])
                / scores["persistence"]
                if scores["persistence"] else None
            ),
            "ceunia_vs_linear_improvement_pct": (
                100 * (scores["linear"] - scores["ceunia"])
                / scores["linear"]
                if scores["linear"] else None
            ),
        }

    def export_records(self):
        return [asdict(r) for r in self.records]
