"""Bounded descriptive drift monitor. Recommendations only; no model updates or actions."""
from __future__ import annotations
import math
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from typing import Any

@dataclass(frozen=True)
class DriftPolicy:
    window_size: int = 5
    min_relative_increase: float = 0.5
    min_absolute_increase: float = 100.0
    def __post_init__(self):
        if isinstance(self.window_size, bool) or not isinstance(self.window_size, int) or self.window_size < 2:
            raise ValueError("window_size_must_be_integer_at_least_2")
        for name in ("min_relative_increase", "min_absolute_increase"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(f"{name}_must_be_finite_nonnegative_number")

class ForecastDriftMonitor:
    """Compare two consecutive windows of settled forecast errors."""
    def __init__(self, *, policy: DriftPolicy = DriftPolicy()):
        if not isinstance(policy, DriftPolicy): raise ValueError("policy_must_be_DriftPolicy")
        self.policy = policy
        self._rows: deque[dict[str, Any]] = deque(maxlen=policy.window_size * 2)
        self._last_observed_at: datetime | None = None
    @property
    def history_size(self): return len(self._rows)
    def add_settled(self, record: dict[str, Any]) -> dict[str, Any]:
        required = ("forecast_id", "observed_at", "absolute_error", "baseline_absolute_error")
        if not isinstance(record, dict) or any(k not in record for k in required):
            raise ValueError("settled_record_missing_required_fields")
        raw = record["observed_at"]
        if not isinstance(raw, str): raise ValueError("observed_at_must_be_iso_timestamp")
        try: timestamp = datetime.fromisoformat(raw)
        except ValueError as exc: raise ValueError("observed_at_must_be_iso_timestamp") from exc
        if timestamp.tzinfo is None or timestamp.utcoffset() is None: raise ValueError("observed_at_must_be_timezone_aware")
        if self._last_observed_at is not None and timestamp <= self._last_observed_at:
            raise ValueError("settlements_must_be_strictly_chronological")
        clean = dict(record)
        for key in ("absolute_error", "baseline_absolute_error"):
            value = clean[key]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(f"{key}_must_be_finite_nonnegative_number")
            clean[key] = float(value)
        if not isinstance(clean["forecast_id"], str) or not clean["forecast_id"].strip():
            raise ValueError("forecast_id_must_be_nonempty_string")
        self._rows.append(clean); self._last_observed_at = timestamp
        return self.evaluate()
    def evaluate(self) -> dict[str, Any]:
        n = self.policy.window_size; rows = list(self._rows)
        if len(rows) < 2*n:
            return {"status":"INSUFFICIENT_HISTORY","n_reference":min(len(rows),n),"n_recent":max(0,len(rows)-n),
                "reference_mae":None,"recent_mae":None,"relative_increase":None,"absolute_increase":None,
                "drift_detected":False,"recommendation":"CONTINUE_MONITORING_WITHIN_EXISTING_PERMISSION",
                "execution":"NOT_EXECUTED","model_updated":False,"permission_change":"NONE","autonomy_change":"NONE",
                "evidence_status":"DESCRIPTIVE_LOCAL_ERROR_MONITORING_ONLY"}
        reference, recent = rows[-2*n:-n], rows[-n:]
        ref = sum(x["absolute_error"] for x in reference)/n
        cur = sum(x["absolute_error"] for x in recent)/n
        delta = cur-ref
        if ref == 0:
            return {
                "status": "RELATIVE_CHANGE_UNDEFINED_ZERO_REFERENCE",
                "n_reference": n, "n_recent": n,
                "reference_mae": ref, "recent_mae": cur,
                "absolute_increase": delta, "relative_increase": None,
                "drift_detected": False,
                "recommendation": "HOLD_AND_GATHER_MORE_OBSERVATIONS",
                "execution": "NOT_EXECUTED", "model_updated": False,
                "permission_change": "NONE", "autonomy_change": "NONE",
                "evidence_status": "DESCRIPTIVE_LOCAL_ERROR_MONITORING_ONLY",
            }
        relative = delta/ref
        detected = delta >= self.policy.min_absolute_increase and relative >= self.policy.min_relative_increase
        baseline = sum(x["baseline_absolute_error"] for x in recent)/n
        return {"status":"POTENTIAL_DRIFT_REQUIRES_HUMAN_REVIEW" if detected else "NO_DRIFT_THRESHOLD_CROSSED",
            "n_reference":n,"n_recent":n,"reference_mae":ref,"recent_mae":cur,"absolute_increase":delta,
            "relative_increase":relative,"recent_baseline_mae":baseline,
            "recent_model_vs_baseline":"MODEL_WORSE_THAN_BASELINE" if cur>baseline else "MODEL_NOT_WORSE_THAN_BASELINE",
            "drift_detected":detected,
            "recommendation":"PAUSE_AND_REQUEST_HUMAN_REVIEW" if detected else "CONTINUE_MONITORING_WITHIN_EXISTING_PERMISSION",
            "execution":"NOT_EXECUTED","model_updated":False,"permission_change":"NONE","autonomy_change":"NONE",
            "evidence_status":"DESCRIPTIVE_LOCAL_ERROR_MONITORING_ONLY"}
