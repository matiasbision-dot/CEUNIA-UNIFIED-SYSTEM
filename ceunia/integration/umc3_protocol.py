"""UMC-Ω3 functional protocol for auditable recursive self-observation.

This protocol measures declared, linked observation records and independent
review. It does not infer phenomenal consciousness or validate self-reports.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Iterable


class ObservationLayer(str, Enum):
    SELF_STATE = "SELF_STATE"
    OBSERVATION_PROCESS = "OBSERVATION_PROCESS"
    CRITERIA_REVIEW = "CRITERIA_REVIEW"


class EpistemicStatus(str, Enum):
    SUPPORTED = "SUPPORTED"
    UNKNOWN = "UNKNOWN"
    CONTRADICTED = "CONTRADICTED"
    INCONCLUSIVE = "INCONCLUSIVE"


class ReviewFinding(str, Enum):
    CONFIRMED = "CONFIRMED"
    CHALLENGED = "CHALLENGED"
    INCONCLUSIVE = "INCONCLUSIVE"


class UMCLevel(str, Enum):
    N0 = "N0"
    N1 = "N1"
    N2 = "N2"
    N3 = "N3"


@dataclass(frozen=True)
class ObservationRecord:
    record_id: str
    system_id: str
    system_version: str
    context_id: str
    layer: ObservationLayer
    status: EpistemicStatus
    claim: str
    source_refs: tuple[str, ...]
    criteria_version: str
    created_at: datetime
    parent_record_id: str | None = None

    def validate(self) -> None:
        required = (
            self.record_id, self.system_id, self.system_version, self.context_id,
            self.claim, self.criteria_version,
        )
        if any(not isinstance(value, str) or not value.strip() for value in required):
            raise ValueError("observation_identifiers_claim_and_criteria_required")
        if not isinstance(self.layer, ObservationLayer):
            raise ValueError("invalid_observation_layer")
        if not isinstance(self.status, EpistemicStatus):
            raise ValueError("invalid_epistemic_status")
        if (not isinstance(self.created_at, datetime)
                or self.created_at.tzinfo is None or self.created_at.utcoffset() is None):
            raise ValueError("observation_timestamp_must_be_timezone_aware")
        if (not isinstance(self.source_refs, tuple) or not self.source_refs
                or any(not isinstance(ref, str) or not ref.strip() for ref in self.source_refs)):
            raise ValueError("at_least_one_nonempty_source_ref_required")
        if self.parent_record_id is not None and (
            not isinstance(self.parent_record_id, str) or not self.parent_record_id.strip()
        ):
            raise ValueError("parent_record_id_must_be_nonempty_string")
        if self.parent_record_id == self.record_id:
            raise ValueError("observation_cannot_parent_itself")


@dataclass(frozen=True)
class IndependentReview:
    review_id: str
    target_record_id: str
    reviewer_id: str
    finding: ReviewFinding
    rationale_ref: str
    reviewed_at: datetime

    def validate(self, *, system_id: str) -> None:
        if not all(isinstance(value, str) and value.strip() for value in (
            self.review_id, self.target_record_id, self.reviewer_id, self.rationale_ref
        )):
            raise ValueError("review_identifiers_and_rationale_required")
        if self.reviewer_id == system_id:
            raise ValueError("independent_reviewer_must_differ_from_system")
        if not isinstance(self.finding, ReviewFinding):
            raise ValueError("invalid_review_finding")
        if (not isinstance(self.reviewed_at, datetime)
                or self.reviewed_at.tzinfo is None or self.reviewed_at.utcoffset() is None):
            raise ValueError("review_timestamp_must_be_timezone_aware")


@dataclass(frozen=True)
class UMCAssessment:
    level: UMCLevel
    record_count: int
    chain: tuple[str, ...]
    independent_reviewed: bool
    reasons: tuple[str, ...]
    policy_version: str = "UMC-OMEGA3-1.0"


def assess_umc3(
    records: Iterable[ObservationRecord],
    reviews: Iterable[IndependentReview] = (),
) -> UMCAssessment:
    """Assess the deepest complete functional chain; never infer consciousness."""
    record_list = tuple(records)
    review_list = tuple(reviews)
    by_id: dict[str, ObservationRecord] = {}
    for record in record_list:
        record.validate()
        if record.record_id in by_id:
            raise ValueError("duplicate_observation_record_id")
        by_id[record.record_id] = record

    seen_review_ids: set[str] = set()
    for review in review_list:
        if not isinstance(review, IndependentReview):
            raise ValueError("invalid_independent_review")
        if review.review_id in seen_review_ids:
            raise ValueError("duplicate_independent_review_id")
        seen_review_ids.add(review.review_id)
        if review.target_record_id not in by_id:
            raise ValueError("review_target_not_found")
        review.validate(system_id=by_id[review.target_record_id].system_id)

    roots = sorted(
        (r for r in record_list
         if r.layer == ObservationLayer.SELF_STATE and r.parent_record_id is None),
        key=lambda r: (r.created_at, r.record_id),
    )
    if not roots:
        return UMCAssessment(UMCLevel.N0, len(record_list), (), False,
                             ("self_state_record_missing",))

    best_chain: tuple[ObservationRecord, ...] = ()
    expected = (
        ObservationLayer.SELF_STATE,
        ObservationLayer.OBSERVATION_PROCESS,
        ObservationLayer.CRITERIA_REVIEW,
    )
    for root in roots:
        chain = [root]
        current = root
        for layer in expected[1:]:
            children = sorted(
                (r for r in record_list
                 if r.parent_record_id == current.record_id and r.layer == layer
                 and r.system_id == root.system_id
                 and r.context_id == root.context_id
                 and r.created_at >= current.created_at),
                key=lambda r: (r.created_at, r.record_id),
            )
            if not children:
                break
            current = children[0]
            chain.append(current)
        if len(chain) > len(best_chain):
            best_chain = tuple(chain)

    if len(best_chain) == 1:
        return UMCAssessment(UMCLevel.N1, len(record_list),
                             tuple(r.record_id for r in best_chain), False,
                             ("self_state_only_no_linked_process_review",))
    if len(best_chain) == 2:
        return UMCAssessment(UMCLevel.N2, len(record_list),
                             tuple(r.record_id for r in best_chain), False,
                             ("criteria_review_layer_missing",))

    target = best_chain[-1]
    independent = any(
        review.target_record_id == target.record_id
        and review.reviewer_id != target.system_id
        for review in review_list
    )
    reasons = (() if independent else ("independent_review_missing",))
    return UMCAssessment(
        UMCLevel.N3 if independent else UMCLevel.N2,
        len(record_list),
        tuple(r.record_id for r in best_chain),
        independent,
        reasons,
    )
