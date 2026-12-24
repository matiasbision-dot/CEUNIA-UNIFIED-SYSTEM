"""CEUNIA sensory integration primitives.

This module is deliberately transport- and hardware-agnostic. It validates
observations, evaluates a simple calibrated baseline, recommends a PA state,
and creates a hash-linked evidence envelope. It does not read sensors,
control actuators, or authorize external actions.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from typing import Literal


SourceKind = Literal["measured", "simulated"]
PARecommendation = Literal["CONTINUE", "RECALIBRATE", "ABSTAIN"]


@dataclass(frozen=True)
class SensorObservation:
    sensor_id: str
    observed_at: str
    value: float
    unit: str
    source_kind: SourceKind
    calibration_id: str | None
    temperature_c: float | None = None
    reference_value: float | None = None

    def validate(self) -> None:
        if not self.sensor_id.strip():
            raise ValueError("sensor_id is required")
        if not self.unit.strip():
            raise ValueError("unit is required")
        if self.source_kind not in ("measured", "simulated"):
            raise ValueError("source_kind must be measured or simulated")
        parsed = datetime.fromisoformat(self.observed_at.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            raise ValueError("observed_at must include a timezone")
        for name in ("value", "temperature_c", "reference_value"):
            item = getattr(self, name)
            if item is not None and not math.isfinite(item):
                raise ValueError(f"{name} must be finite")


@dataclass(frozen=True)
class MetaObservation:
    status: Literal["IN_RANGE", "OUT_OF_RANGE", "UNVERIFIABLE"]
    deviation_sigma: float | None
    recommendation: PARecommendation
    rationale: str


def evaluate_observation(
    observation: SensorObservation,
    *,
    baseline_mean: float,
    baseline_std: float,
    threshold_sigma: float = 3.0,
) -> MetaObservation:
    """Evaluate a reading against a declared baseline; never actuates."""
    observation.validate()
    if not all(math.isfinite(x) for x in (baseline_mean, baseline_std, threshold_sigma)):
        raise ValueError("baseline and threshold values must be finite")
    if baseline_std <= 0 or threshold_sigma <= 0:
        raise ValueError("baseline_std and threshold_sigma must be positive")
    if not observation.calibration_id:
        return MetaObservation(
            "UNVERIFIABLE", None, "ABSTAIN",
            "Missing calibration_id; measurement cannot be trusted for a decision.",
        )
    deviation = abs(observation.value - baseline_mean) / baseline_std
    if deviation > threshold_sigma:
        return MetaObservation(
            "OUT_OF_RANGE", deviation, "RECALIBRATE",
            "Observation exceeds the declared baseline threshold.",
        )
    return MetaObservation(
        "IN_RANGE", deviation, "CONTINUE",
        "Observation is within the declared baseline threshold.",
    )


def make_cer_event(
    observation: SensorObservation,
    assessment: MetaObservation,
    *,
    previous_hash: str | None = None,
    event_id: str | None = None,
) -> dict:
    """Create a deterministic, hash-linked event envelope.

    The hash protects content integrity only; it does not prove authorship,
    instrument calibration, or the truth of the underlying measurement.
    """
    observation.validate()
    payload = {
        "schema_version": "ceunia.sensor-observation.v1",
        "event_id": event_id or "unspecified",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "observation": asdict(observation),
        "assessment": asdict(assessment),
        "previous_hash": previous_hash,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    payload["event_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return payload
