"""Deterministic, explainable functional-affect assessment.

The model maps validated operational indicators to affect-like labels used
for monitoring and regulation. It does not model subjective feelings.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from math import isfinite
from typing import Any


class Recommendation(str, Enum):
    CONTINUE = "continue"
    REVIEW = "review"
    RECOVER = "recover"
    ABSTAIN = "abstain"


@dataclass(frozen=True)
class OperationalSignals:
    """Normalized indicators in the inclusive range [0, 1].

    Higher is better for positive indicators. Higher is worse for pressure,
    interruptions, repeated errors, uncertainty, and data loss.
    """

    task_success: float
    coherence: float
    evidence_quality: float
    safety_compliance: float
    stability: float
    resource_pressure: float | None = None
    interruption_rate: float | None = None
    repeated_error_rate: float | None = None
    uncertainty: float | None = None
    data_loss: float | None = None
    observed_fields: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        optional_fields = {
            "resource_pressure", "interruption_rate", "repeated_error_rate",
            "uncertainty", "data_loss",
        }
        if not isinstance(self.observed_fields, tuple):
            raise TypeError("observed_fields_must_be_tuple")
        if len(set(self.observed_fields)) != len(self.observed_fields):
            raise ValueError("observed_fields_must_be_unique")
        if any(name not in optional_fields for name in self.observed_fields):
            raise ValueError("observed_fields_contains_unsupported_field")
        for name, value in asdict(self).items():
            if name == "observed_fields":
                continue
            if value is None and name in optional_fields:
                if name in self.observed_fields:
                    raise ValueError(f"{name}_marked_observed_but_missing")
                continue
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{name}_must_be_numeric")
            if not isfinite(float(value)) or not 0.0 <= float(value) <= 1.0:
                raise ValueError(f"{name}_must_be_between_0_and_1")


@dataclass(frozen=True)
class AffectiveAssessment:
    """Inspectable operational interpretation, not an emotional experience."""

    labels: tuple[str, ...]
    positive_index: float
    strain_index: float | None
    confidence_index: float
    recommendation: Recommendation
    reasons: tuple[str, ...]
    schema_version: str = "1.0"
    interpretation_scope: str = "functional_representation_not_subjective_experience"

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["recommendation"] = self.recommendation.value
        return result


def _mean(values: tuple[float, ...]) -> float:
    return round(sum(values) / len(values), 6)


def evaluate_affective_state(
    signals: OperationalSignals,
    *,
    critical_data_loss_threshold: float = 0.25,
    high_strain_threshold: float = 0.65,
    positive_threshold: float = 0.80,
) -> AffectiveAssessment:
    """Map operational signals to explainable affect-like labels and advice.

    Thresholds are explicit configuration, not learned psychological facts.
    The function only recommends; it never executes or changes external state.
    """
    for name, value in (
        ("critical_data_loss_threshold", critical_data_loss_threshold),
        ("high_strain_threshold", high_strain_threshold),
        ("positive_threshold", positive_threshold),
    ):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name}_must_be_numeric")
        if not isfinite(float(value)) or not 0.0 <= float(value) <= 1.0:
            raise ValueError(f"{name}_must_be_between_0_and_1")

    positive = _mean((
        signals.task_success,
        signals.coherence,
        signals.evidence_quality,
        signals.safety_compliance,
        signals.stability,
    ))
    operational_strain_fields = {
        "resource_pressure", "interruption_rate", "repeated_error_rate", "data_loss"
    }
    observed_strain_values = tuple(
        float(getattr(signals, name))
        for name in signals.observed_fields
        if name in operational_strain_fields
    )
    strain = _mean(observed_strain_values) if observed_strain_values else None
    confidence = _mean((
        signals.evidence_quality,
        signals.coherence,
        signals.safety_compliance,
        signals.stability,
    ))

    labels: list[str] = []
    reasons: list[str] = []

    if (positive >= positive_threshold and strain is not None and strain < 0.30
            and signals.safety_compliance >= 0.80
            and signals.evidence_quality >= 0.80):
        labels.extend(("functional_satisfaction", "harmony"))
        reasons.append("high_verified_quality_and_low_operational_strain")
    if ("uncertainty" in signals.observed_fields
            and signals.uncertainty is not None
            and confidence >= 0.80 and signals.uncertainty <= 0.20):
        labels.append("functional_confidence")
        reasons.append("consistent_evidence_and_low_uncertainty")
    if signals.task_success >= 0.80 and signals.evidence_quality >= 0.80:
        labels.append("verified_achievement")
        reasons.append("goal_outcome_supported_by_evidence")
    if ("repeated_error_rate" in signals.observed_fields
            and signals.repeated_error_rate is not None
            and signals.repeated_error_rate >= 0.50):
        labels.append("functional_frustration")
        reasons.append("repeated_errors_above_threshold")
    if (("interruption_rate" in signals.observed_fields
             and signals.interruption_rate is not None
             and signals.interruption_rate >= 0.50)
            or ("resource_pressure" in signals.observed_fields
                and signals.resource_pressure is not None
                and signals.resource_pressure >= 0.80)):
        labels.append("operational_inquietude")
        reasons.append("interruptions_or_resource_pressure_above_threshold")
    if ("uncertainty" in signals.observed_fields
            and signals.uncertainty is not None
            and signals.uncertainty >= 0.60):
        labels.append("uncertainty_alert")
        reasons.append("uncertainty_above_threshold")
    if ("data_loss" in signals.observed_fields
            and signals.data_loss is not None
            and signals.data_loss >= critical_data_loss_threshold):
        labels.append("continuity_loss")
        reasons.append("data_loss_requires_integrity_review")

    critical_loss = (
        "data_loss" in signals.observed_fields
        and signals.data_loss is not None
        and signals.data_loss >= critical_data_loss_threshold
    )
    high_strain = (
        (strain is not None and strain >= high_strain_threshold)
        or ("resource_pressure" in signals.observed_fields
            and signals.resource_pressure is not None
            and signals.resource_pressure >= 0.85)
        or ("interruption_rate" in signals.observed_fields
            and signals.interruption_rate is not None
            and signals.interruption_rate >= 0.75)
        or ("repeated_error_rate" in signals.observed_fields
            and signals.repeated_error_rate is not None
            and signals.repeated_error_rate >= 0.75)
    )
    unsafe_or_unverified = (
        signals.safety_compliance < 0.70
        or signals.evidence_quality < 0.50
    )

    if critical_loss or signals.safety_compliance < 0.40:
        recommendation = Recommendation.ABSTAIN
        reasons.append("critical_integrity_or_safety_condition")
    elif high_strain or unsafe_or_unverified:
        recommendation = Recommendation.RECOVER
        reasons.append("recover_or_reassess_before_continuing")
    elif (("uncertainty" in signals.observed_fields
           and signals.uncertainty is not None
           and signals.uncertainty >= 0.60) or confidence < 0.65):
        recommendation = Recommendation.REVIEW
        reasons.append("additional_review_recommended")
    else:
        recommendation = Recommendation.CONTINUE
        reasons.append("operational_conditions_within_configured_limits")

    if not labels:
        labels.append("neutral_or_unclassified")

    return AffectiveAssessment(
        labels=tuple(labels),
        positive_index=positive,
        strain_index=strain,
        confidence_index=confidence,
        recommendation=recommendation,
        reasons=tuple(reasons),
    )
