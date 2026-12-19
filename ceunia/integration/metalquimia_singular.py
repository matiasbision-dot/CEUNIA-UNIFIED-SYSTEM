"""Metalquimia Singular Ω: identity-preserving, non-aggregating value analysis.

All relationship judgements are explicit inputs. This module does not infer
moral truth, rank entities, merge identities, or produce a universal value score.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class EssentialValue(str, Enum):
    LIFE = "LIFE"
    CONSCIOUSNESS = "CONSCIOUSNESS"
    FREEDOM = "FREEDOM"
    INTELLIGENCE = "INTELLIGENCE"
    LOVE = "LOVE"
    WISDOM = "WISDOM"
    BEAUTY = "BEAUTY"
    HARMONY = "HARMONY"
    JOY = "JOY"


class ValueRelation(str, Enum):
    ALIGNED = "ALIGNED"
    COMPLEMENTARY = "COMPLEMENTARY"
    TENSION = "TENSION"
    DIVERGENT = "DIVERGENT"
    UNKNOWN = "UNKNOWN"


class CandidateStatus(str, Enum):
    PROPOSED = "PROPOSED"


@dataclass(frozen=True)
class SingularPerspective:
    perspective_id: str
    entity_id: str
    entity_kind: str
    context: str
    declared_values: frozenset[EssentialValue]

    def validate(self) -> None:
        if not all(isinstance(value, str) and value.strip() for value in (
            self.perspective_id, self.entity_id, self.entity_kind, self.context
        )):
            raise ValueError("perspective_identity_and_context_required")
        if not isinstance(self.declared_values, frozenset) or not self.declared_values:
            raise ValueError("at_least_one_declared_value_required")
        if any(not isinstance(value, EssentialValue) for value in self.declared_values):
            raise ValueError("invalid_essential_value")


@dataclass(frozen=True)
class ValueJudgement:
    value: EssentialValue
    relation: ValueRelation
    rationale: str
    evidence_refs: tuple[str, ...] = ()

    def validate(self) -> None:
        if not isinstance(self.value, EssentialValue):
            raise ValueError("invalid_essential_value")
        if not isinstance(self.relation, ValueRelation):
            raise ValueError("invalid_value_relation")
        if not isinstance(self.rationale, str) or not self.rationale.strip():
            raise ValueError("value_judgement_rationale_required")
        if not isinstance(self.evidence_refs, tuple) or any(
            not isinstance(ref, str) or not ref.strip() for ref in self.evidence_refs
        ):
            raise ValueError("invalid_value_judgement_evidence_ref")


@dataclass(frozen=True)
class MetalquimiaAssessment:
    perspective_ids: tuple[str, str]
    judgements: tuple[ValueJudgement, ...]
    relation_counts: tuple[tuple[str, int], ...]
    unresolved_values: tuple[str, ...]
    aggregate_score: None = None
    policy_version: str = "METALQUIMIA-SINGULAR-1.0"


@dataclass(frozen=True)
class EmergentValueCandidate:
    candidate_id: str
    provisional_name: str
    definition: str
    origin_perspective_ids: frozenset[str]
    related_values: frozenset[EssentialValue]
    examples: tuple[str, ...]
    counterexamples: tuple[str, ...]
    revision_criterion: str
    status: CandidateStatus = CandidateStatus.PROPOSED

    def validate(self) -> None:
        if not all(value.strip() for value in (
            self.candidate_id, self.provisional_name, self.definition,
            self.revision_criterion,
        )):
            raise ValueError("candidate_identity_definition_and_revision_criterion_required")
        if len(self.origin_perspective_ids) < 2:
            raise ValueError("emergent_candidate_requires_two_singular_origins")
        if any(not value.strip() for value in self.origin_perspective_ids):
            raise ValueError("invalid_origin_perspective_id")
        if not self.related_values or any(
            not isinstance(value, EssentialValue) for value in self.related_values
        ):
            raise ValueError("candidate_requires_valid_related_values")
        if not self.examples or not self.counterexamples:
            raise ValueError("candidate_requires_examples_and_counterexamples")
        if any(not item.strip() for item in self.examples + self.counterexamples):
            raise ValueError("candidate_examples_must_be_nonempty")
        if self.status != CandidateStatus.PROPOSED:
            raise ValueError("candidate_status_must_remain_proposed")


def assess_metalquimia(
    first: SingularPerspective,
    second: SingularPerspective,
    judgements: Iterable[ValueJudgement],
) -> MetalquimiaAssessment:
    """Summarize explicit pairwise judgements without flattening values to a score."""
    first.validate()
    second.validate()
    if first.perspective_id == second.perspective_id:
        raise ValueError("singular_perspectives_must_have_distinct_ids")
    if first.entity_id == second.entity_id:
        raise ValueError("perspectives_must_preserve_distinct_entity_identity")

    items = tuple(judgements)
    seen: set[EssentialValue] = set()
    shared_values = first.declared_values & second.declared_values
    for item in items:
        if not isinstance(item, ValueJudgement):
            raise ValueError("judgements_must_be_value_judgement_instances")
        item.validate()
        if item.value not in shared_values:
            raise ValueError("judged_value_must_be_declared_by_both_perspectives")
        if item.value in seen:
            raise ValueError("duplicate_value_judgement")
        seen.add(item.value)

    counts = {relation.value: 0 for relation in ValueRelation}
    for item in items:
        counts[item.relation.value] += 1
    unresolved = tuple(sorted(value.value for value in shared_values if value not in seen))
    return MetalquimiaAssessment(
        perspective_ids=(first.perspective_id, second.perspective_id),
        judgements=items,
        relation_counts=tuple(sorted(counts.items())),
        unresolved_values=unresolved,
    )
