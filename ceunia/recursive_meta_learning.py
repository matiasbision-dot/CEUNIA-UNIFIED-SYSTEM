"""CEUNIA Ω: bounded online recursive predictive meta-learning.

This is an event-driven scalar forecasting primitive, not a general intelligence
or autonomous production service. Each observation scores the previous forecast,
updates an exponentially weighted predictor, and recursively adjusts its
adaptation controls. Optional Ω12 persistence records a pseudonymous stream key.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import math
import uuid
from typing import Any

DEFAULT_EVENT_TYPE = "RECURSIVE_META_LEARNING_STEP"

def _timestamp(value: str | None) -> str:
    if value is None:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp_must_be_timezone_aware_iso8601")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("timestamp_must_be_timezone_aware_iso8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp_must_be_timezone_aware_iso8601")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

def _finite_number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field}_must_be_finite_number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{field}_must_be_finite_number")
    return result

class RecursivePredictiveMetaLearner:
    """Online EWMA forecaster with bounded recursive meta-adaptation.

    Calls to observe are the real-time integration point; scheduling and
    ingestion are responsibilities of the host application.
    """
    def __init__(self, ledger=None, *, initial_alpha: float = 0.35,
                 meta_depth: int = 3, adaptation_rate: float = 0.08,
                 min_alpha: float = 0.02, max_alpha: float = 0.98,
                 history_window: int = 20):
        self.initial_alpha = _finite_number(initial_alpha, "initial_alpha")
        self.adaptation_rate = _finite_number(adaptation_rate, "adaptation_rate")
        self.min_alpha = _finite_number(min_alpha, "min_alpha")
        self.max_alpha = _finite_number(max_alpha, "max_alpha")
        if not 0 < self.min_alpha < self.max_alpha < 1:
            raise ValueError("alpha_bounds_must_be_ordered_inside_zero_and_one")
        if not self.min_alpha <= self.initial_alpha <= self.max_alpha:
            raise ValueError("initial_alpha_outside_bounds")
        if isinstance(meta_depth, bool) or not isinstance(meta_depth, int) or not 1 <= meta_depth <= 4:
            raise ValueError("meta_depth_must_be_between_1_and_4")
        if isinstance(history_window, bool) or not isinstance(history_window, int) or history_window < 2:
            raise ValueError("history_window_must_be_at_least_2")
        if not 0 < self.adaptation_rate <= 0.5:
            raise ValueError("adaptation_rate_must_be_in_(0,0.5]")
        if ledger is not None and not callable(getattr(ledger, "append", None)):
            raise ValueError("ledger_must_support_append")
        self.ledger = ledger
        self.meta_depth = meta_depth
        self.history_window = history_window
        self._streams: dict[str, dict] = {}

    @staticmethod
    def _stream_ref(stream_id: str) -> str:
        return hashlib.sha256(stream_id.encode("utf-8")).hexdigest()

    def observe(self, stream_id: str, value: float, *, timestamp: str | None = None) -> dict:
        if not isinstance(stream_id, str) or not stream_id.strip() or stream_id != stream_id.strip():
            raise ValueError("stream_id_required_and_trimmed")
        observed = _finite_number(value, "value")
        at = _timestamp(timestamp)
        key = self._stream_ref(stream_id)
        state = self._streams.get(key)
        if state is None:
            state = {
                "estimate": observed, "alpha": self.initial_alpha,
                "meta_rates": [self.adaptation_rate / (i + 1) for i in range(self.meta_depth)],
                "previous_error": None, "errors": [], "observations": 0,
                "last_timestamp": None,
            }
            prediction, error, improved = None, None, None
        else:
            if state["last_timestamp"] and at < state["last_timestamp"]:
                raise ValueError("observations_must_be_chronological_per_stream")
            prediction = state["estimate"]
            error = abs(observed - prediction)
            previous_error = state["previous_error"]
            improved = previous_error is not None and error < previous_error
            if previous_error is not None:
                for level, rate in enumerate(state["meta_rates"]):
                    if improved:
                        state["alpha"] += rate * (self.max_alpha - state["alpha"])
                        state["meta_rates"][level] = min(rate * 1.05, 0.25)
                    else:
                        state["alpha"] -= rate * (state["alpha"] - self.min_alpha)
                        state["meta_rates"][level] = max(rate * 0.95, 0.001)
                    state["alpha"] = min(self.max_alpha, max(self.min_alpha, state["alpha"]))
            state["errors"].append(error)
            state["errors"] = state["errors"][-self.history_window:]
            state["previous_error"] = error
            state["estimate"] = state["alpha"] * observed + (1.0 - state["alpha"]) * state["estimate"]
        state["observations"] += 1
        state["last_timestamp"] = at
        self._streams[key] = state
        mae = sum(state["errors"]) / len(state["errors"]) if state["errors"] else None
        result = {
            "stream_ref": key, "timestamp": at, "observation": observed,
            "prediction": prediction, "absolute_error": error,
            "improved_vs_previous_error": improved,
            "next_prediction": state["estimate"], "alpha": state["alpha"],
            "meta_depth": self.meta_depth, "meta_rates": tuple(state["meta_rates"]),
            "observations": state["observations"], "rolling_mae": mae,
            "evaluation_status": "WARMUP" if error is None else "SCORED",
            "scope": "ONLINE_SCALAR_FORECAST_NOT_CAUSAL",
        }
        if self.ledger is not None:
            event_id = f"recursive-meta-learning:{uuid.uuid4()}"
            self.ledger.append(event_id, DEFAULT_EVENT_TYPE, result)
            result["ledger_event_id"] = event_id
        return result

    def predict(self, stream_id: str) -> dict:
        if not isinstance(stream_id, str) or not stream_id.strip() or stream_id != stream_id.strip():
            raise ValueError("stream_id_required_and_trimmed")
        state = self._streams.get(self._stream_ref(stream_id))
        if state is None:
            return {"available": False, "reason": "stream_not_observed"}
        return {
            "available": True, "stream_ref": self._stream_ref(stream_id),
            "prediction": state["estimate"], "alpha": state["alpha"],
            "meta_depth": self.meta_depth, "observations": state["observations"],
            "rolling_mae": sum(state["errors"]) / len(state["errors"]) if state["errors"] else None,
            "scope": "ONE_STEP_AHEAD_SCALAR_FORECAST",
        }

    def reset(self, stream_id: str) -> bool:
        if not isinstance(stream_id, str) or not stream_id.strip() or stream_id != stream_id.strip():
            raise ValueError("stream_id_required_and_trimmed")
        return self._streams.pop(self._stream_ref(stream_id), None) is not None
