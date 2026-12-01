"""CEUNIA Ω11 bounded environmental meta-observer.

Consumes only declared technical telemetry. It emits an auditable observation
and a human-review recommendation; it never adapts tools, changes permissions,
contacts people, or executes actions.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class EnvironmentSignals:
    observed_at: datetime
    latency_ms: float
    available: bool
    error_count: int
    connection_lost: bool
    source: str = "declared_technical_telemetry"

    def __post_init__(self) -> None:
        if not isinstance(self.observed_at, datetime):
            raise ValueError("observed_at_must_be_datetime")
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at_must_be_timezone_aware")
        if isinstance(self.latency_ms, bool) or not isinstance(self.latency_ms, (int, float)) or not math.isfinite(self.latency_ms) or self.latency_ms < 0:
            raise ValueError("latency_ms_must_be_finite_nonnegative_number")
        if not isinstance(self.available, bool) or not isinstance(self.connection_lost, bool):
            raise ValueError("availability_and_connection_lost_must_be_boolean")
        if isinstance(self.error_count, bool) or not isinstance(self.error_count, int) or self.error_count < 0:
            raise ValueError("error_count_must_be_nonnegative_integer")
        if self.source != "declared_technical_telemetry":
            raise ValueError("unsupported_signal_source")


@dataclass(frozen=True)
class ObserverPolicy:
    latency_warning_ms: float = 1500.0
    latency_stop_ms: float = 5000.0
    errors_warning: int = 1
    errors_stop: int = 3

    def __post_init__(self) -> None:
        for name in ("latency_warning_ms", "latency_stop_ms"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(f"{name}_must_be_finite_nonnegative_number")
        if self.latency_warning_ms > self.latency_stop_ms:
            raise ValueError("latency_warning_must_not_exceed_stop")
        for name in ("errors_warning", "errors_stop"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name}_must_be_nonnegative_integer")
        if self.errors_warning > self.errors_stop:
            raise ValueError("errors_warning_must_not_exceed_stop")


def observe_environment(
    signals: EnvironmentSignals, *, policy: ObserverPolicy = ObserverPolicy()
) -> dict[str, Any]:
    """Classify one telemetry snapshot and propose, but never execute, a response."""
    if not isinstance(signals, EnvironmentSignals):
        raise ValueError("signals_must_be_EnvironmentSignals")
    if not isinstance(policy, ObserverPolicy):
        raise ValueError("policy_must_be_ObserverPolicy")

    critical: list[str] = []
    warnings: list[str] = []
    if not signals.available:
        critical.append("environment_unavailable")
    if signals.connection_lost:
        critical.append("connection_lost")
    if signals.latency_ms >= policy.latency_stop_ms:
        critical.append("latency_at_or_above_stop_threshold")
    elif signals.latency_ms >= policy.latency_warning_ms:
        warnings.append("latency_at_or_above_warning_threshold")
    if signals.error_count >= policy.errors_stop:
        critical.append("errors_at_or_above_stop_threshold")
    elif signals.error_count >= policy.errors_warning:
        warnings.append("errors_at_or_above_warning_threshold")

    if critical:
        status, recommendation = "CRITICAL", "STOP_AND_REQUEST_HUMAN_REVIEW"
    elif warnings:
        status, recommendation = "DEGRADED", "PAUSE_AND_REQUEST_HUMAN_REVIEW"
    else:
        status, recommendation = "NORMAL", "CONTINUE_WITHIN_EXISTING_PERMISSION"

    payload = {
        "schema": "CEUNIA-OMEGA11-ENVIRONMENT-OBSERVATION-1.0",
        "observed_at": signals.observed_at.isoformat(),
        "signals": {
            "latency_ms": float(signals.latency_ms),
            "available": signals.available,
            "error_count": signals.error_count,
            "connection_lost": signals.connection_lost,
            "source": signals.source,
        },
        "policy": asdict(policy),
        "status": status,
        "warnings": warnings,
        "critical_conditions": critical,
        "recommendation": recommendation,
        "execution": "NOT_EXECUTED",
        "permission_change": "NONE",
        "personal_data_collected": False,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    payload["content_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return payload
