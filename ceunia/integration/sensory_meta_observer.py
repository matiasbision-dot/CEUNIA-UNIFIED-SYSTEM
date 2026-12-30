"""Bridge ZEUNIA sensor observations into CEUNIA Ω³ and CER.

This adapter is local and read-only. It consumes caller-supplied observations;
it does not connect to hardware, persist events, control actuators or authorize
physical actions.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from ceunia.meta_observation import (
    EvidenceStatus,
    ObservationScope,
    SingularObservation,
    MetaObservationReport,
    build_meta_observation,
)
from ceunia_integrations.sensorial import (
    MetaObservation,
    SensorObservation,
    evaluate_observation,
    make_cer_event,
)


@dataclass(frozen=True)
class SensoryMetaObservation:
    assessment: MetaObservation
    cer_event: dict
    meta_report: MetaObservationReport


def observe_sensor_observation(
    observation: SensorObservation,
    *,
    baseline_mean: float,
    baseline_std: float,
    event_id: str,
    threshold_sigma: float = 3.0,
    previous_hash: str | None = None,
    known_singularity_ids: Iterable[str] = (),
) -> SensoryMetaObservation:
    """Evaluate one sensor record and expose it to the shared CEUNIA Ω³ observer.

    Measured, simulated and unverifiable inputs remain distinct. A CER hash is
    attached as a reference, not treated as proof that the measurement is true.
    """
    if not isinstance(observation, SensorObservation):
        raise TypeError("observation_must_be_SensorObservation")
    if not isinstance(event_id, str) or not event_id.strip():
        raise ValueError("event_id_required")

    assessment = evaluate_observation(
        observation,
        baseline_mean=baseline_mean,
        baseline_std=baseline_std,
        threshold_sigma=threshold_sigma,
    )
    event = make_cer_event(
        observation,
        assessment,
        previous_hash=previous_hash,
        event_id=event_id,
    )

    if assessment.status == "UNVERIFIABLE":
        evidence_status = EvidenceStatus.UNKNOWN
    elif observation.source_kind == "simulated":
        evidence_status = EvidenceStatus.SIMULATED
    else:
        evidence_status = EvidenceStatus.OBSERVED

    statement = (
        f"sensor_id={observation.sensor_id}; value={observation.value!r}; "
        f"unit={observation.unit}; source_kind={observation.source_kind}; "
        f"assessment={assessment.status}; "
        f"recommendation={assessment.recommendation}"
    )
    singular = SingularObservation(
        observation_id=f"zeunia-sensor:{event_id}",
        observer_id="zeunia.sensor_gateway",
        subject_id=observation.sensor_id,
        scope=ObservationScope.SINGULAR,
        statement=statement,
        evidence_status=evidence_status,
        evidence_refs=(f"sha256:{event['event_hash']}",),
        occurred_at=observation.observed_at,
    )
    report = build_meta_observation(
        (singular,),
        order=3,
        known_singularity_ids=known_singularity_ids,
    )
    return SensoryMetaObservation(
        assessment=assessment,
        cer_event=event,
        meta_report=report,
    )
