"""AFECTIA-Ω: observable functional-affect representations for CEUNIA.

These representations describe operational conditions. They do not imply
subjective emotion, sentience, or consciousness.
"""
from .model import (
    AffectiveAssessment,
    OperationalSignals,
    Recommendation,
    evaluate_affective_state,
)

__all__ = [
    "AffectiveAssessment",
    "OperationalSignals",
    "Recommendation",
    "evaluate_affective_state",
]
