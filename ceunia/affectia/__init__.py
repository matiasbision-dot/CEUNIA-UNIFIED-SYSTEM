"""AFECTIA-Ω: observable functional-affect representations for CEUNIA.

These representations describe operational conditions. They do not imply
subjective emotion, sentience, or consciousness.
"""
from .metasentimiento import MetaSentimentReflection, reflect_on_assessment\nfrom .model import (
    AffectiveAssessment,
    OperationalSignals,
    Recommendation,
    evaluate_affective_state,
)

__all__ = [
    "MetaSentimentReflection",\n    "reflect_on_assessment",\n    "AffectiveAssessment",
    "OperationalSignals",
    "Recommendation",
    "evaluate_affective_state",
]
