"""CEUNIA Ω: bounded online recursive predictive meta-learning.

Event-driven scalar forecasting with scored one-step predictions, bounded
recursive meta-adaptation, and deterministic state recovery from Ω12 snapshots.
The host application remains responsible for event ingestion and scheduling.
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
    return parsed.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")

def _finite_number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field}_must_be_finite_number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{field}_must_be_finite_number")
    return result

class RecursivePredictiveMetaLearner:
    def __init__(self, ledger=None, *, initial_alpha: float = 0.35,
                 meta_depth: int = 3, adaptation_rate: float = 0.08,
                 min_alpha: float = 0.02, max_alpha: float = 0.98,
                 history_window: int = 20, restore: bool = True):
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
        if restore and ledger is not None and not callable(getattr(ledger, "read_events", None)):
            raise ValueError("restore_requires_ledger_read_events")
        self.ledger = ledger
        self.meta_depth = meta_depth
        self.history_window = history_window
        self._streams: dict[str, dict] = {}
        self._restored_events = 0
        if restore and ledger is not None:
            self._restore()

    @staticmethod
    def _stream_ref(stream_id: str) -> str:
        return hashlib.sha256(stream_id.encode("utf-8")).hexdigest()

    def _restore(self):
        verification = self.ledger.verify() if callable(getattr(self.ledger, "verify", None)) else {"valid": False}
        if not verification.get("valid"):
            raise ValueError("ledger_integrity_verification_failed")
        for event in self.ledger.read_events(DEFAULT_EVENT_TYPE):
            payload = event.get("payload")
            if event.get("redacted") or not isinstance(payload, dict):
                continue
            snapshot = payload.get("state_snapshot")
            if not isinstance(snapshot, dict):
                continue
            key = snapshot.get("stream_ref")
            if not isinstance(key, str) or len(key) != 64:
                raise ValueError("invalid_stream_snapshot")
            self._validate_snapshot(snapshot)
            self._streams[key] = {
                "estimate": snapshot["estimate"], "alpha": snapshot["alpha"],
                "meta_rates": list(snapshot["meta_rates"]),
                "previous_error": snapshot["previous_error"],
                "errors": list(snapshot["errors"]),
                "observations": snapshot["observations"],
                "last_timestamp": snapshot["last_timestamp"],
            }
            self._restored_events += 1

    def _validate_snapshot(self, snapshot):
        for name in ("estimate", "alpha"):
            _finite_number(snapshot.get(name), name)
        if not self.min_alpha <= snapshot["alpha"] <= self.max_alpha:
            raise ValueError("snapshot_alpha_outside_bounds")
        rates = snapshot.get("meta_rates")
        if not isinstance(rates, list) or len(rates) != self.meta_depth:
            raise ValueError("snapshot_meta_depth_mismatch")
        for rate in rates:
            if not 0 < _finite_number(rate, "meta_rate") <= 0.5:
                raise ValueError("snapshot_meta_rate_outside_bounds")
        errors = snapshot.get("errors")
        if not isinstance(errors, list) or len(errors) > self.history_window:
            raise ValueError("snapshot_error_window_invalid")
        for error in errors:
            if _finite_number(error, "error") < 0:
                raise ValueError("snapshot_error_must_be_nonnegative")
        previous_error = snapshot.get("previous_error")
        if previous_error is not None and _finite_number(previous_error, "previous_error") < 0:
            raise ValueError("snapshot_previous_error_must_be_nonnegative")
        if isinstance(snapshot.get("observations"), bool) or not isinstance(snapshot.get("observations"), int) or snapshot["observations"] < 1:
            raise ValueError("snapshot_observations_invalid")
        _timestamp(snapshot.get("last_timestamp"))

    def observe(self, stream_id: str, value: float, *, timestamp: str | None = None,
                event_id: str | None = None, source_event_digest: str | None = None) -> dict:
        if not isinstance(stream_id, str) or not stream_id.strip() or stream_id != stream_id.strip():
            raise ValueError("stream_id_required_and_trimmed")
        observed = _finite_number(value, "value")
        at = _timestamp(timestamp)
        if (event_id is None) != (source_event_digest is None):
            raise ValueError("event_id_and_source_event_digest_must_be_provided_together")
        if event_id is not None:
            if not isinstance(event_id, str) or not event_id.strip() or event_id != event_id.strip():
                raise ValueError("event_id_required_and_trimmed")
            if (not isinstance(source_event_digest, str) or len(source_event_digest) != 64
                    or any(char not in "0123456789abcdef" for char in source_event_digest)):
                raise ValueError("source_event_digest_must_be_sha256")
            if self.ledger is None:
                raise ValueError("durable_event_idempotency_requires_ledger")
            try:
                existing = self.ledger.read(event_id)
            except KeyError:
                existing = None
            if existing is not None:
                prior = existing.get("payload")
                if not isinstance(prior, dict) or prior.get("source_event_digest") != source_event_digest:
                    raise ValueError("event_id_reused_with_different_source")
                return {**prior, "ledger_event_id": event_id, "duplicate": True}
        key = self._stream_ref(stream_id)
        old_state = self._streams.get(key)
        state = ({
            "estimate": old_state["estimate"], "alpha": old_state["alpha"],
            "meta_rates": list(old_state["meta_rates"]),
            "previous_error": old_state["previous_error"],
            "errors": list(old_state["errors"]),
            "observations": old_state["observations"],
            "last_timestamp": old_state["last_timestamp"],
        } if old_state else {
            "estimate": observed, "alpha": self.initial_alpha,
            "meta_rates": [self.adaptation_rate / (i + 1) for i in range(self.meta_depth)],
            "previous_error": None, "errors": [], "observations": 0,
            "last_timestamp": None,
        })
        if state["last_timestamp"] and at <= state["last_timestamp"]:
            raise ValueError("observations_must_be_strictly_chronological_per_stream")
        if old_state is None:
            prediction, error, improved = None, None, None
        else:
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
        mae = sum(state["errors"]) / len(state["errors"]) if state["errors"] else None
        snapshot = {
            "stream_ref": key, "estimate": state["estimate"], "alpha": state["alpha"],
            "meta_rates": list(state["meta_rates"]), "previous_error": state["previous_error"],
            "errors": list(state["errors"]), "observations": state["observations"],
            "last_timestamp": at,
        }
        result = {
            "stream_ref": key, "timestamp": at, "observation": observed,
            "prediction": prediction, "absolute_error": error,
            "improved_vs_previous_error": improved,
            "next_prediction": state["estimate"], "alpha": state["alpha"],
            "meta_depth": self.meta_depth, "meta_rates": tuple(state["meta_rates"]),
            "observations": state["observations"], "rolling_mae": mae,
            "evaluation_status": "WARMUP" if error is None else "SCORED",
            "scope": "ONLINE_SCALAR_FORECAST_NOT_CAUSAL",
            "state_snapshot": snapshot,
            "duplicate": False,
        }
        if source_event_digest is not None:
            result["source_event_digest"] = source_event_digest
        if self.ledger is not None:
            persisted_event_id = event_id or f"recursive-meta-learning:{uuid.uuid4()}"
            self.ledger.append(persisted_event_id, DEFAULT_EVENT_TYPE, result)
            result["ledger_event_id"] = persisted_event_id
        self._streams[key] = state
        return result

    def predict(self, stream_id: str) -> dict:
        if not isinstance(stream_id, str) or not stream_id.strip() or stream_id != stream_id.strip():
            raise ValueError("stream_id_required_and_trimmed")
        state = self._streams.get(self._stream_ref(stream_id))
        if state is None:
            return {"available": False, "reason": "stream_not_observed"}
        return {"available": True, "stream_ref": self._stream_ref(stream_id),
            "prediction": state["estimate"], "alpha": state["alpha"],
            "meta_depth": self.meta_depth, "observations": state["observations"],
            "rolling_mae": sum(state["errors"]) / len(state["errors"]) if state["errors"] else None,
            "restored_events": self._restored_events, "scope": "ONE_STEP_AHEAD_SCALAR_FORECAST"}

    def reset(self, stream_id: str) -> bool:
        if not isinstance(stream_id, str) or not stream_id.strip() or stream_id != stream_id.strip():
            raise ValueError("stream_id_required_and_trimmed")
        return self._streams.pop(self._stream_ref(stream_id), None) is not None
