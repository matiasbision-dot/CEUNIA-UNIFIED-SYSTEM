"""Functional meta-observation across CEUNIA Neogenesis runtime events.

Negative evidence remains distinct from unknown and simulated evidence. This
adapter is read-only: it summarizes an existing runtime and grants no authority.
"""
from __future__ import annotations

from typing import Iterable

from ceunia.meta_observation import (
    EvidenceStatus,
    ObservationScope,
    SingularObservation,
    MetaObservationReport,
    build_meta_observation,
)
from ceunia.neogenesis_runtime import EvidenceLevel, EventKind, NeogenesisRuntime


_SCOPE_BY_KIND = {
    EventKind.OBSERVATION.value: ObservationScope.SINGULAR,
    EventKind.HYPOTHESIS.value: ObservationScope.RELATIONAL,
    EventKind.EVALUATION.value: ObservationScope.RELATIONAL,
    EventKind.PUNTO_ALBEDRIO.value: ObservationScope.SYSTEMIC,
    EventKind.ACTION_RESULT.value: ObservationScope.SYSTEMIC,
}

_EVIDENCE_MAP = {
    EvidenceLevel.PROVISIONAL.value: EvidenceStatus.PROVISIONAL,
    EvidenceLevel.VERIFIED.value: EvidenceStatus.TESTED,
    EvidenceLevel.NEGATIVE.value: EvidenceStatus.NEGATIVE,
    EvidenceLevel.UNKNOWN.value: EvidenceStatus.UNKNOWN,
}


def observe_neogenesis_runtime(
    runtime: NeogenesisRuntime,
    *,
    known_singularity_ids: Iterable[str] = (),
    order: int = 3,
) -> MetaObservationReport:
    """Build Ω¹/Ω²/Ω³ report from an immutable view of runtime events.

    Event payloads, timestamps, evidence references and negative findings are
    retained as source-labelled observations. No event is executed or changed.
    """
    if not isinstance(runtime, NeogenesisRuntime):
        raise ValueError("runtime_must_be_NeogenesisRuntime")
    observations = []
    for event in runtime.events:
        try:
            scope = _SCOPE_BY_KIND[event.kind]
            evidence = _EVIDENCE_MAP[event.evidence_level]
        except KeyError as exc:
            raise ValueError("runtime_contains_unsupported_event_classification") from exc
        observations.append(
            SingularObservation(
                observation_id=f"neogenesis:{event.event_id}",
                observer_id="ceunia.neogenesis_runtime",
                subject_id=event.event_id,
                scope=scope,
                statement=event.content,
                evidence_status=evidence,
                evidence_refs=tuple(event.evidence_refs),
                occurred_at=event.occurred_at,
            )
        )
    return build_meta_observation(
        observations,
        order=order,
        known_singularity_ids=known_singularity_ids,
    )
