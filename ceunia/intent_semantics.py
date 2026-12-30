"""CEUNIA ONECLICK semantic intent primitives (local, deterministic).

MISI-Ω captures only caller-supplied intent fields. IES-Ω scores an interaction,
not a person. CSE-Ω stores an optional proposal without replacing the original.
This module performs no persistence, profiling, routing, permission grant or execution.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class IntentContract:
    intent_id: str
    original_expression: str
    objective: str
    expected_result: str
    constraints: tuple[str, ...] = ()
    minimal_context: tuple[str, ...] = ()
    uncertainties: tuple[str, ...] = ()
    permissions: tuple[str, ...] = ()
    success_criteria: tuple[str, ...] = ()

    def validate(self) -> tuple[str, ...]:
        errors: list[str] = []
        for name in ("intent_id", "original_expression", "objective", "expected_result"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                errors.append(name + "_required")
        for name in ("constraints", "minimal_context", "uncertainties", "permissions", "success_criteria"):
            value = getattr(self, name)
            if not isinstance(value, tuple) or any(not isinstance(x, str) or not x.strip() for x in value):
                errors.append(name + "_must_be_tuple_of_nonempty_strings")
        if not self.permissions:
            errors.append("permissions_not_declared")
        if not self.success_criteria:
            errors.append("success_criteria_required")
        return tuple(errors)

    @property
    def ready_for_planning(self) -> bool:
        return not self.validate()


@dataclass(frozen=True)
class SemanticEfficiency:
    """Dimension scores for one interaction; deliberately no person-level rank."""
    intent_precision: float
    information_sufficiency: float
    contextual_concision: float
    ambiguity_resolution: float
    resolvability: float
    context_complexity: str
    accessibility_adjustment: str = "not_assessed"

    def validate(self) -> None:
        for name in ("intent_precision", "information_sufficiency", "contextual_concision",
                     "ambiguity_resolution", "resolvability"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
                raise ValueError(name + "_must_be_between_zero_and_one")
        if not isinstance(self.context_complexity, str) or not self.context_complexity.strip():
            raise ValueError("context_complexity_required")
        if not isinstance(self.accessibility_adjustment, str) or not self.accessibility_adjustment.strip():
            raise ValueError("accessibility_adjustment_required")


@dataclass(frozen=True)
class ReformulationProposal:
    original_expression: str
    suggested_expression: str
    rationale: str
    accepted: bool = False

    def __post_init__(self) -> None:
        for name in ("original_expression", "suggested_expression", "rationale"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                raise ValueError(name + "_required")


def build_intent_contract(**fields) -> IntentContract:
    """Build and validate an explicit intent contract; never infer missing permissions."""
    contract = IntentContract(**fields)
    errors = contract.validate()
    if errors:
        raise ValueError("intent_contract_incomplete:" + ",".join(errors))
    return contract


def evaluate_interaction(metrics: SemanticEfficiency) -> Mapping[str, object]:
    """Return inspectable per-dimension measures, never a social/user ranking."""
    if not isinstance(metrics, SemanticEfficiency):
        raise TypeError("metrics_must_be_SemanticEfficiency")
    metrics.validate()
    return {
        "scope": "INTERACTION_ONLY",
        "person_ranking": False,
        "dimensions": {
            "intent_precision": metrics.intent_precision,
            "information_sufficiency": metrics.information_sufficiency,
            "contextual_concision": metrics.contextual_concision,
            "ambiguity_resolution": metrics.ambiguity_resolution,
            "resolvability": metrics.resolvability,
        },
        "context_complexity": metrics.context_complexity,
        "accessibility_adjustment": metrics.accessibility_adjustment,
    }


def propose_reformulation(original: str, suggestion: str, rationale: str) -> ReformulationProposal:
    """Create a reviewable suggestion while preserving the supplied original verbatim."""
    return ReformulationProposal(original, suggestion, rationale, accepted=False)
