"""CEUNIA Ω³ functional meta-observation across singularities and the whole.

This module builds an auditable functional representation of observations. It
does not claim or infer phenomenal consciousness, grant authority, or execute
code/metacode.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import hashlib
import json
from typing import Iterable


class ObservationScope(str, Enum):
    SINGULAR = "singular"
    RELATIONAL = "relational"
    SYSTEMIC = "systemic"


class EvidenceStatus(str, Enum):
    OBSERVED = "observed"
    PROVISIONAL = "provisional"
    TESTED = "tested"
    SIMULATED = "simulated"
    NEGATIVE = "negative"
    ASSERTED = "asserted"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class SingularObservation:
    observation_id: str
    observer_id: str
    subject_id: str
    scope: ObservationScope
    statement: str
    evidence_status: EvidenceStatus
    evidence_refs: tuple[str, ...] = ()
    related_ids: tuple[str, ...] = ()
    occurred_at: str = ""

    def validate(self) -> None:
        for field in ("observation_id", "observer_id", "subject_id", "statement", "occurred_at"):
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip() or value != value.strip():
                raise ValueError(f"{field}_required_and_trimmed")
        if not isinstance(self.scope, ObservationScope):
            raise ValueError("scope_must_be_ObservationScope")
        if not isinstance(self.evidence_status, EvidenceStatus):
            raise ValueError("evidence_status_must_be_EvidenceStatus")
        for field in ("evidence_refs", "related_ids"):
            values = getattr(self, field)
            if not isinstance(values, tuple) or any(
                not isinstance(item, str) or not item.strip() or item != item.strip()
                for item in values
            ):
                raise ValueError(f"{field}_must_be_tuple_of_trimmed_strings")
            if len(values) != len(set(values)):
                raise ValueError(f"{field}_must_be_unique")


@dataclass(frozen=True)
class MetaObservationReport:
    report_id: str
    order: int
    observation_count: int
    singularities: tuple[str, ...]
    observed_count: int
    provisional_count: int
    tested_count: int
    simulated_count: int
    negative_count: int
    asserted_count: int
    unknown_count: int
    unresolved_relations: tuple[str, ...]
    coverage_ratio: float
    evidence_ratio: float
    limitations: tuple[str, ...]
    source_digest: str

    def to_dict(self) -> dict:
        return asdict(self)


def build_meta_observation(
    observations: Iterable[SingularObservation],
    *,
    order: int = 3,
    known_singularity_ids: Iterable[str] = (),
) -> MetaObservationReport:
    """Create a deterministic system view while preserving evidence classes.

    order 1 summarizes singular observations, order 2 includes relational
    references, and order 3 includes systemic observations. No order is a
    claim about subjective experience.
    """
    if isinstance(order, bool) or order not in (1, 2, 3):
        raise ValueError("order_must_be_1_2_or_3")
    items = tuple(observations)
    if any(not isinstance(item, SingularObservation) for item in items):
        raise ValueError("observations_must_be_SingularObservation")
    ids = [item.observation_id for item in items]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_observation_id")
    for item in items:
        item.validate()

    if isinstance(known_singularity_ids, (str, bytes)):
        raise ValueError("known_singularity_ids_must_be_iterable_of_strings")
    try:
        known_items = tuple(known_singularity_ids)
    except TypeError as exc:
        raise ValueError("known_singularity_ids_must_be_iterable_of_strings") from exc
    if any(not isinstance(item, str) or not item.strip() or item != item.strip()
           for item in known_items):
        raise ValueError("known_singularity_ids_must_be_nonempty_trimmed_strings")
    if len(known_items) != len(set(known_items)):
        raise ValueError("known_singularity_ids_must_be_unique")
    known = tuple(sorted(known_items))
    visible = tuple(
        item for item in items
        if order == 3
        or (order == 2 and item.scope in {ObservationScope.SINGULAR, ObservationScope.RELATIONAL})
        or (order == 1 and item.scope is ObservationScope.SINGULAR)
    )
    singularities = tuple(sorted({item.observer_id for item in visible} | set(known)))
    observed = sum(item.evidence_status is EvidenceStatus.OBSERVED for item in visible)
    provisional = sum(item.evidence_status is EvidenceStatus.PROVISIONAL for item in visible)
    tested = sum(item.evidence_status is EvidenceStatus.TESTED for item in visible)
    simulated = sum(item.evidence_status is EvidenceStatus.SIMULATED for item in visible)
    negative = sum(item.evidence_status is EvidenceStatus.NEGATIVE for item in visible)
    asserted = sum(item.evidence_status is EvidenceStatus.ASSERTED for item in visible)
    unknown = sum(item.evidence_status is EvidenceStatus.UNKNOWN for item in visible)
    referenced = {related for item in visible for related in item.related_ids}
    present = set(singularities) | {item.subject_id for item in visible}
    unresolved = tuple(sorted(referenced - present))
    observed_singularities = {item.observer_id for item in visible}
    coverage = (
        len(observed_singularities & set(known)) / len(known)
        if known
        else 0.0
    )
    evidence_count = observed + tested + negative
    evidence_ratio = evidence_count / len(visible) if visible else 0.0
    source = [asdict(item) for item in visible]
    canonical = json.dumps(source, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    limitations = (
        "Functional meta-observation only; no inference of phenomenal consciousness.",
        "Evidence labels and references are caller-supplied and require independent verification.",
        "Aggregation does not resolve contradictions or grant authority.",
    )
    return MetaObservationReport(
        report_id=f"omega3-{digest[:16]}",
        order=order,
        observation_count=len(visible),
        singularities=singularities,
        observed_count=observed,
        provisional_count=provisional,
        tested_count=tested,
        simulated_count=simulated,
        negative_count=negative,
        asserted_count=asserted,
        unknown_count=unknown,
        unresolved_relations=unresolved,
        coverage_ratio=coverage,
        evidence_ratio=evidence_ratio,
        limitations=limitations,
        source_digest=digest,
    )
