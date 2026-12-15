"""METASENTIMIENTO Ω: second-order reflection over functional affect states.

This layer compares operational assessments over time. It does not claim
that the system experiences the represented states.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from .model import AffectiveAssessment, Recommendation


@dataclass(frozen=True)
class MetaSentimentReflection:
    """Auditable reflection on changes between two functional assessments."""

    trend: str
    current_labels: tuple[str, ...]
    emerged_labels: tuple[str, ...]
    resolved_labels: tuple[str, ...]
    positive_delta: float
    strain_delta: float
    confidence_delta: float
    explanation: tuple[str, ...]
    recommended_attention: Recommendation
    interpretation_scope: str = "second_order_operational_reflection_not_subjective_experience"

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["recommended_attention"] = self.recommended_attention.value
        return result


def reflect_on_assessment(
    current: AffectiveAssessment,
    previous: AffectiveAssessment | None = None,
) -> MetaSentimentReflection:
    """Explain how the current affective representation differs from history.

    Deltas are current minus previous. Positive strain delta means worsening.
    This function is stateless: persistence and authorization belong to
    CEUNIA memory/runtime layers.
    """
    if previous is None:
        return MetaSentimentReflection(
            trend="initial",
            current_labels=current.labels,
            emerged_labels=current.labels,
            resolved_labels=(),
            positive_delta=0.0,
            strain_delta=0.0,
            confidence_delta=0.0,
            explanation=("initial_functional_affect_observation",),
            recommended_attention=current.recommendation,
        )

    current_labels = set(current.labels)
    previous_labels = set(previous.labels)
    positive_delta = round(current.positive_index - previous.positive_index, 6)
    strain_delta = round(current.strain_index - previous.strain_index, 6)
    confidence_delta = round(current.confidence_index - previous.confidence_index, 6)

    if positive_delta > 0.05 and strain_delta < 0.05:
        trend = "improving"
        explanation = ("functional_quality_improved_without_material_strain_increase",)
    elif strain_delta > 0.05 or positive_delta < -0.05:
        trend = "degrading"
        explanation = ("operational_strain_increased_or_functional_quality_declined",)
    else:
        trend = "stable"
        explanation = ("no_material_change_in_functional_indices",)

    emerged = tuple(sorted(current_labels - previous_labels))
    resolved = tuple(sorted(previous_labels - current_labels))
    if emerged:
        explanation += ("new_functional_labels_detected",)
    if resolved:
        explanation += ("previous_functional_labels_no_longer_present",)

    attention_rank = {
        Recommendation.CONTINUE: 0,
        Recommendation.REVIEW: 1,
        Recommendation.RECOVER: 2,
        Recommendation.ABSTAIN: 3,
    }
    attention = max(
        (current.recommendation, previous.recommendation),
        key=lambda item: attention_rank[item],
    )

    if attention == Recommendation.ABSTAIN:
        explanation += ("integrity_or_safety_abstention_requires_priority",)
    elif attention == Recommendation.RECOVER:
        explanation += ("recovery_recommended_before_resuming",)
    elif attention == Recommendation.REVIEW:
        explanation += ("additional_review_recommended",)

    return MetaSentimentReflection(
        trend=trend,
        current_labels=current.labels,
        emerged_labels=emerged,
        resolved_labels=resolved,
        positive_delta=positive_delta,
        strain_delta=strain_delta,
        confidence_delta=confidence_delta,
        explanation=explanation,
        recommended_attention=attention,
    )
