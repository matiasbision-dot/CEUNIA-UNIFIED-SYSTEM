"""AFECTIA-Ω: observable functional-affect representations for CEUNIA.

These representations describe operational conditions. They do not imply
subjective emotion, sentience, or consciousness.
"""
from .metasentimiento import MetaSentimentReflection, reflect_on_assessment
from .model import (
    AffectiveAssessment,
    OperationalSignals,
    Recommendation,
    evaluate_affective_state,
)

__all__ = [
    "MetaSentimentReflection",
    "reflect_on_assessment",
    "AffectiveAssessment",
    "OperationalSignals",
    "Recommendation",
    "evaluate_affective_state",
]
