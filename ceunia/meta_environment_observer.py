"""CEUNIA Ω11 Meta-MAA: bounded temporal memory and transparent technical forecast.

Synthetic/local analytics only. No execution, permission changes, or autonomy increase.
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from ceunia.environment_observer import EnvironmentSignals, ObserverPolicy, observe_environment


@dataclass(frozen=True)
class MetaMAAPolicy:
    history_limit: int = 12
    forecast_window: int = 5
    persistence_count: int = 3

    def __post_init__(self) -> None:
        for name in ("history_limit", "forecast_window", "persistence_count"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name}_must_be_positive_integer")
        if self.forecast_window > self.history_limit:
            raise ValueError("forecast_window_must_not_exceed_history_limit")
        if self.persistence_count > self.history_limit:
            raise ValueError("persistence_count_must_not_exceed_history_limit")


class MetaMAA:
    """Keeps a bounded, ordered window of MAA snapshots and emits cautious signals."""

    def __init__(
        self,
        *,
        policy: MetaMAAPolicy = MetaMAAPolicy(),
        observer_policy: ObserverPolicy = ObserverPolicy(),
    ) -> None:
        if not isinstance(policy, MetaMAAPolicy):
            raise ValueError("policy_must_be_MetaMAAPolicy")
        if not isinstance(observer_policy, ObserverPolicy):
            raise ValueError("observer_policy_must_be_ObserverPolicy")
        self.policy = policy
        self.observer_policy = observer_policy
        self._history: deque[dict[str, Any]] = deque(maxlen=policy.history_limit)
        self._last_timestamp: datetime | None = None

    @property
    def history_size(self) -> int:
        return len(self._history)

    def observe(self, signals: EnvironmentSignals) -> dict[str, Any]:
        """Store one validated MAA observation and summarize recent temporal behavior."""
        if not isinstance(signals, EnvironmentSignals):
            raise ValueError("signals_must_be_EnvironmentSignals")
        if self._last_timestamp is not None and signals.observed_at <= self._last_timestamp:
            raise ValueError("observations_must_be_strictly_chronological")

        snapshot = observe_environment(signals, policy=self.observer_policy)
        self._history.append(snapshot)
        self._last_timestamp = signals.observed_at

        recent = list(self._history)
        latencies = [float(item["signals"]["latency_ms"]) for item in recent]
        window = latencies[-self.policy.forecast_window:]
        forecast = statistics.median(window)
        deviations = [abs(value - forecast) for value in window]
        mad = statistics.median(deviations)
        spread = 1.4826 * mad
        lower = max(0.0, forecast - spread)
        upper = forecast + spread

        statuses = [item["status"] for item in recent]
        degraded_or_worse = 0
        for status in reversed(statuses):
            if status == "NORMAL":
                break
            degraded_or_worse += 1
        persistent = degraded_or_worse >= self.policy.persistence_count

        payload = {
            "schema": "CEUNIA-OMEGA11-META-MAA-1.0",
            "observed_at": signals.observed_at.isoformat(),
            "history_size": len(recent),
            "history_limit": self.policy.history_limit,
            "recent_statuses": statuses[-self.policy.forecast_window:],
            "consecutive_degraded_or_critical": degraded_or_worse,
            "persistent_degradation_detected": persistent,
            "latency_forecast": {
                "method": "rolling_median",
                "window_n": len(window),
                "next_latency_ms_point": forecast,
                "robust_spread_ms": spread,
                "descriptive_band_ms": [lower, upper],
                "interpretation": "descriptive_robust_band_not_a_probability_interval",
            },
            "recommendation": (
                "PAUSE_AND_REQUEST_HUMAN_REVIEW"
                if persistent else snapshot["recommendation"]
            ),
            "underlying_observation": snapshot,
            "execution": "NOT_EXECUTED",
            "permission_change": "NONE",
            "autonomy_change": "NONE",
            "personal_data_collected": False,
            "evidence_status": "SYNTHETIC_OR_LOCAL_TECHNICAL_OBSERVATION_ONLY",
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
        payload["content_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return payload

    def evaluate_forecast(self, predicted_latency_ms: float, observed_latency_ms: float) -> dict[str, float]:
        """Score one already-issued point forecast against its subsequent observation."""
        for name, value in (("predicted_latency_ms", predicted_latency_ms),
                            ("observed_latency_ms", observed_latency_ms)):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(f"{name}_must_be_finite_nonnegative_number")
        error = float(observed_latency_ms) - float(predicted_latency_ms)
        return {
            "predicted_latency_ms": float(predicted_latency_ms),
            "observed_latency_ms": float(observed_latency_ms),
            "absolute_error_ms": abs(error),
            "signed_error_ms": error,
        }
