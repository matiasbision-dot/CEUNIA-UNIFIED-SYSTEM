"""Metalquimia Singular Ω: identity-preserving multi-perspective analysis.

This module aggregates explicit pairwise judgements into a network view without
ranking entities, collapsing values, or inferring moral truth or consciousness.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from itertools import combinations
from typing import Iterable

from ceunia.integration.metalquimia_singular import (
    EssentialValue,
    SingularPerspective,
    ValueJudgement,
    ValueRelation,
)


@dataclass(frozen=True)
class PairwiseValueJudgement:
    left_perspective_id: str
    right_perspective_id: str
    judgement: ValueJudgement

    def validate(self, perspectives: dict[str, SingularPerspective]) -> None:
        if (not isinstance(self.left_perspective_id, str) or not self.left_perspective_id.strip()
                or not isinstance(self.right_perspective_id, str) or not self.right_perspective_id.strip()):
            raise ValueError("pairwise_perspective_ids_required")
        if self.left_perspective_id == self.right_perspective_id:
            raise ValueError("pairwise_perspectives_must_be_distinct")
        if self.left_perspective_id not in perspectives or self.right_perspective_id not in perspectives:
            raise ValueError("pairwise_perspective_not_in_network")
        if not isinstance(self.judgement, ValueJudgement):
            raise ValueError("pairwise_judgement_must_be_value_judgement")
        self.judgement.validate()
        left = perspectives[self.left_perspective_id]
        right = perspectives[self.right_perspective_id]
        if left.entity_id == right.entity_id:
            raise ValueError("pairwise_entities_must_be_distinct")
        if self.judgement.value not in left.declared_values or self.judgement.value not in right.declared_values:
            raise ValueError("judged_value_must_be_declared_by_both_perspectives")


@dataclass(frozen=True)
class RelationalObservation:
    observation_id: str
    observer_id: str
    participant_ids: tuple[str, ...]
    observation_type: str
    context: str
    claim: str
    source_refs: tuple[str, ...]
    created_at: datetime

    def validate(self, perspective_ids: set[str]) -> None:
        if not all(isinstance(value, str) and value.strip() for value in (
            self.observation_id, self.observer_id, self.observation_type,
            self.context, self.claim,
        )):
            raise ValueError("relational_observation_fields_required")
        if len(self.participant_ids) < 2 or len(set(self.participant_ids)) != len(self.participant_ids):
            raise ValueError("relational_observation_requires_distinct_multiple_participants")
        if any(pid not in perspective_ids for pid in self.participant_ids):
            raise ValueError("relational_observation_participant_not_in_network")
        if (not isinstance(self.source_refs, tuple) or not self.source_refs
                or any(not isinstance(ref, str) or not ref.strip() for ref in self.source_refs)):
            raise ValueError("relational_observation_source_refs_required")
        if (not isinstance(self.created_at, datetime)
                or self.created_at.tzinfo is None or self.created_at.utcoffset() is None):
            raise ValueError("relational_observation_timestamp_must_be_timezone_aware")


@dataclass(frozen=True)
class MultisingularAssessment:
    perspective_ids: tuple[str, ...]
    entity_ids: tuple[str, ...]
    pair_count: int
    supplied_judgement_count: int
    relation_counts: tuple[tuple[str, int], ...]
    value_relation_counts: tuple[tuple[str, tuple[tuple[str, int], ...]], ...]
    unassessed_slots: tuple[tuple[str, str, str], ...]
    relational_observations: tuple[RelationalObservation, ...]
    aggregate_score: None = None
    ranking: None = None
    policy_version: str = "METALQUIMIA-MULTISINGULAR-1.0"


def assess_multisingular_network(
    perspectives: Iterable[SingularPerspective],
    judgements: Iterable[PairwiseValueJudgement],
    relational_observations: Iterable[RelationalObservation] = (),
) -> MultisingularAssessment:
    """Build a transparent network summary from explicit pairwise inputs.

    Coverage slots are generated only for values declared by both members of a
    pair. Missing slots remain visible; no relation is imputed for them.
    """
    members = tuple(perspectives)
    if len(members) < 2:
        raise ValueError("multisingular_network_requires_at_least_two_perspectives")

    by_id: dict[str, SingularPerspective] = {}
    entity_ids: set[str] = set()
    for member in members:
        if not isinstance(member, SingularPerspective):
            raise ValueError("network_members_must_be_singular_perspectives")
        member.validate()
        if member.perspective_id in by_id:
            raise ValueError("duplicate_perspective_id")
        if member.entity_id in entity_ids:
            raise ValueError("duplicate_entity_identity")
        by_id[member.perspective_id] = member
        entity_ids.add(member.entity_id)

    pair_slots: set[tuple[str, str, str]] = set()
    for left, right in combinations(sorted(by_id), 2):
        shared_values = by_id[left].declared_values & by_id[right].declared_values
        for value in shared_values:
            pair_slots.add((left, right, value.value))

    supplied: dict[tuple[str, str, str], ValueRelation] = {}
    for item in judgements:
        if not isinstance(item, PairwiseValueJudgement):
            raise ValueError("judgements_must_be_pairwise_value_judgements")
        item.validate(by_id)
        left, right = sorted((item.left_perspective_id, item.right_perspective_id))
        key = (left, right, item.judgement.value.value)
        if key not in pair_slots:
            raise ValueError("judgement_slot_not_available")
        if key in supplied:
            raise ValueError("duplicate_pairwise_value_judgement")
        supplied[key] = item.judgement.relation

    counts = {relation.value: 0 for relation in ValueRelation}
    per_value = {
        value.value: {relation.value: 0 for relation in ValueRelation}
        for value in EssentialValue
    }
    for (_, _, value), relation in supplied.items():
        counts[relation.value] += 1
        per_value[value][relation.value] += 1

    observations = tuple(relational_observations)
    seen_observation_ids: set[str] = set()
    for observation in observations:
        if not isinstance(observation, RelationalObservation):
            raise ValueError("observations_must_be_relational_observations")
        observation.validate(set(by_id))
        if observation.observation_id in seen_observation_ids:
            raise ValueError("duplicate_relational_observation_id")
        seen_observation_ids.add(observation.observation_id)

    missing = tuple(sorted(pair_slots - set(supplied)))
    return MultisingularAssessment(
        perspective_ids=tuple(sorted(by_id)),
        entity_ids=tuple(by_id[pid].entity_id for pid in sorted(by_id)),
        pair_count=len(members) * (len(members) - 1) // 2,
        supplied_judgement_count=len(supplied),
        relation_counts=tuple(sorted(counts.items())),
        value_relation_counts=tuple(
            (value, tuple(sorted(value_counts.items())))
            for value, value_counts in sorted(per_value.items())
        ),
        unassessed_slots=missing,
        relational_observations=observations,
    )
