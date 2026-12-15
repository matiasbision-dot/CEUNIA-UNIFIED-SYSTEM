"""MEIC Ω executive staff runtime integration.

Composes the existing meta-observer, operational self-model, Punto Albedrío
trajectory evaluator, and memory ledger. It produces recommendations and
traceable records; it does not execute selected actions.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime

from .memory import CEUNIAMemory
from .meta_autonomy import (
    Alternative,
    DecisionPolicy,
    DecisionRecord,
    ObservationFrame,
    SelfModel,
    evaluate_trajectories,
)
from .meta_observer import CEUNIAMetaObserver


@dataclass(frozen=True)
class MEICAssessment:
    observation: dict
    decision: DecisionRecord
    persisted: bool
    execution_performed: bool = False


class MEICStaff:
    """Highest-level CEUNIA coordination staff for bounded decision support."""

    def __init__(
        self,
        *,
        observer: CEUNIAMetaObserver | None = None,
        memory: CEUNIAMemory | None = None,
        policy: DecisionPolicy | None = None,
    ) -> None:
        self.observer = observer or CEUNIAMetaObserver()
        self.memory = memory or CEUNIAMemory()
        self.policy = policy or DecisionPolicy()

    def assess(
        self,
        *,
        subject: str,
        observed_state: str,
        observer_method: str,
        observer_assumptions: tuple[str, ...],
        self_model: SelfModel,
        meta_observation: str,
        context: str,
        alternatives: tuple[Alternative, ...] | list[Alternative],
        current_alternative_id: str,
        human_authorized: bool = False,
        now: datetime | None = None,
    ) -> MEICAssessment:
        """Observe, meta-observe, evaluate alternatives, and record without execution."""
        frame = ObservationFrame(
            subject=subject,
            observed_state=observed_state,
            observer_method=observer_method,
            observer_assumptions=observer_assumptions,
            self_model=self_model,
            meta_observation=meta_observation,
            context=context,
        )
        observation = self.observer.observe({
            "subject": frame.subject,
            "observed_state": frame.observed_state,
            "observer_method": frame.observer_method,
            "observer_assumptions": frame.observer_assumptions,
            "self_model": asdict(frame.self_model),
            "meta_observation": frame.meta_observation,
            "context": frame.context,
            "observation_order": frame.order.value,
        })
        decision = evaluate_trajectories(
            frame,
            alternatives,
            current_alternative_id=current_alternative_id,
            policy=self.policy,
            human_authorized=human_authorized,
            now=now,
        )
        record = {
            "record_type": "meic_assessment",
            "observation": observation,
            "decision": asdict(decision),
            "execution_performed": False,
        }
        persisted = self.memory.store(record)
        return MEICAssessment(
            observation=observation,
            decision=decision,
            persisted=bool(persisted),
            execution_performed=False,
        )
