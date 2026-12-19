"""CEUNIA Temporal Dual Operator: state difference + prospective candidate.

Inputs are ordered numeric state observations, not wall-clock timestamps.
The operator computes:
  retrospective state difference: c - p
  prospective candidate:          c + p

The candidate is a hypothesis to be scored after the next observation.
It is not a measurement of future elapsed time or a universal forecast.
"""
from dataclasses import dataclass, asdict
from math import isfinite
from typing import Any, Dict, List, Optional


@dataclass
class TemporalRecord:
    index: int
    previous: float
    present: float
    retrospective_difference: float
    prospective_candidate: float
    persistence_prediction: float
    linear_prediction: float
    actual_next: Optional[float] = None
    ceunia_abs_error: Optional[float] = None
    persistence_abs_error: Optional[float] = None
    linear_abs_error: Optional[float] = None


class TemporalDualOperator:
    """Observe a state pair, record a candidate, then score the revealed outcome."""

    def __init__(self, history: Optional[List[float]] = None):
        self.history: List[float] = []
        self.records: List[TemporalRecord] = []
        self.append_history(history or [])

    def append_history(self, values):
        if self.records and self.records[-1].actual_next is None:
            raise ValueError("Reveal the pending prediction before appending observations.")
        validated = []
        for value in values:
            value = float(value)
            if not isfinite(value):
                raise ValueError("All observations must be finite numbers.")
            validated.append(value)
        # Commit atomically only after every input has passed validation.
        self.history.extend(validated)

    def observe_and_predict(self) -> Dict[str, Any]:
        if len(self.history) < 2:
            raise ValueError("At least two observations are required.")
        if self.records and self.records[-1].actual_next is None:
            raise ValueError("Reveal the pending prediction before creating another one.")

        previous, present = self.history[-2], self.history[-1]
        retrospective_difference = present - previous
        prospective_candidate = present + previous
        persistence = present
        linear = present + (present - previous)

        record = TemporalRecord(
            index=len(self.history) - 1,
            previous=previous,
            present=present,
            retrospective_difference=retrospective_difference,
            prospective_candidate=prospective_candidate,
            persistence_prediction=persistence,
            linear_prediction=linear,
        )
        self.records.append(record)
        return {
            "index": record.index,
            "past": {
                "previous_observation": previous,
                "present_observation": present,
                "retrospective_difference": retrospective_difference,
                "formula": "present - previous",
                "interpretation": "state difference; not elapsed time unless inputs are timestamps",
            },
            "present_meta_observation": {
                "observed_pair": [previous, present],
                "difference": retrospective_difference,
                "sign_reflection": -previous,
            },
            "future": {
                "prospective_candidate": prospective_candidate,
                "formula": "present - (-previous) = present + previous",
                "persistence_baseline": persistence,
                "linear_extrapolation_baseline": linear,
                "status": "CANDIDATE_PENDING_OUTCOME",
            },
            "index_semantics": "logical observation index, not wall-clock time",
        }

    def reveal(self, actual_next: float) -> Dict[str, Any]:
        if not self.records or self.records[-1].actual_next is not None:
            raise ValueError("There is no pending prediction to reveal.")
        actual_next = float(actual_next)
        if not isfinite(actual_next):
            raise ValueError("The revealed observation must be a finite number.")

        record = self.records[-1]
        record.actual_next = actual_next
        record.ceunia_abs_error = abs(actual_next - record.prospective_candidate)
        record.persistence_abs_error = abs(actual_next - record.persistence_prediction)
        record.linear_abs_error = abs(actual_next - record.linear_prediction)
        self.history.append(actual_next)

        errors = {
            "ceunia_candidate": record.ceunia_abs_error,
            "persistence": record.persistence_abs_error,
            "linear_extrapolation": record.linear_abs_error,
        }
        return {
            "actual": actual_next,
            "absolute_errors": errors,
            "winner": min(errors, key=errors.get),
        }

    def scorecard(self) -> Dict[str, Any]:
        completed = [r for r in self.records if r.actual_next is not None]
        if not completed:
            return {"n": 0, "status": "NO_REVEALED_OUTCOMES"}

        def mae(field):
            return sum(getattr(r, field) for r in completed) / len(completed)

        scores = {
            "ceunia_candidate": mae("ceunia_abs_error"),
            "persistence": mae("persistence_abs_error"),
            "linear_extrapolation": mae("linear_abs_error"),
        }
        best = min(scores, key=scores.get)
        return {
            "n": len(completed),
            "mae": scores,
            "best_model": best,
            "ceunia_vs_persistence_improvement_pct": (
                100 * (scores["persistence"] - scores["ceunia_candidate"]) / scores["persistence"]
                if scores["persistence"] else None
            ),
            "ceunia_vs_linear_improvement_pct": (
                100 * (scores["linear_extrapolation"] - scores["ceunia_candidate"]) / scores["linear_extrapolation"]
                if scores["linear_extrapolation"] else None
            ),
        }

    def export_records(self):
        return [asdict(r) for r in self.records]
