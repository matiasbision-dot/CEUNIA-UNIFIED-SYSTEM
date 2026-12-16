"""Bridge recursive meta-observation to MEIC Punto Albedrío and CER records.

This is a composition adapter. It records a bounded observation chain, asks
MEICStaff to assess alternatives, and stores a content-addressed trace linking
both outputs. It never executes the recommended action.
"""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from typing import Any, Iterable

from ceunia.metacode.evolution import sha256_json
from core.meic_staff import MEICStaff
from core.meta_autonomy import Alternative, SelfModel
from core.recursive_meta_observer import RecursiveMetaObserver


class RecursiveEvolutionBridge:
    """Compose recursive observation, human-review decision support and CER."""

    def __init__(self, *, observer: RecursiveMetaObserver,
                 meic: MEICStaff, memory: Any) -> None:
        if not isinstance(observer, RecursiveMetaObserver):
            raise TypeError("recursive_observer_required")
        if not isinstance(meic, MEICStaff):
            raise TypeError("meic_staff_required")
        if not callable(getattr(memory, "store", None)):
            raise TypeError("memory_store_method_required")
        if observer.memory is not memory:
            raise ValueError("observer_memory_must_match_bridge_memory")
        if getattr(meic, "memory", None) is not memory:
            raise ValueError("meic_memory_must_match_bridge_memory")
        self.observer = observer
        self.meic = meic
        self.memory = memory

    def assess_cycle(
        self, *, subject: str, observed_state: str, observer_method: str,
        observer_assumptions: tuple[str, ...], meta_observation: str,
        self_model_description: str, system_model: SelfModel, context: str,
        alternatives: Iterable[Alternative], current_alternative_id: str,
        human_authorized: bool = False, now: datetime | None = None,
    ) -> dict[str, Any]:
        """Record three explicit observation orders and obtain a PA assessment."""
        first = self.observer.observe(
            subject=subject, observed_state=observed_state,
            observer_method=observer_method,
            observer_assumptions=observer_assumptions,
        )
        second = self.observer.observe(
            subject=subject, observed_state=observed_state,
            observer_method=observer_method,
            observer_assumptions=observer_assumptions,
            meta_observation=meta_observation, parent=first,
        )
        third = self.observer.observe(
            subject=subject, observed_state=observed_state,
            observer_method=observer_method,
            observer_assumptions=observer_assumptions,
            meta_observation=meta_observation,
            self_model=self_model_description, parent=second,
        )

        assessment = self.meic.assess(
            subject=subject, observed_state=observed_state,
            observer_method=observer_method,
            observer_assumptions=observer_assumptions,
            self_model=system_model, meta_observation=meta_observation,
            context=context, alternatives=tuple(alternatives),
            current_alternative_id=current_alternative_id,
            human_authorized=human_authorized, now=now,
        )

        if not assessment.persisted:
            raise RuntimeError("meic_assessment_memory_store_rejected")

        decision_status = getattr(
            assessment.decision.status, "value", assessment.decision.status
        )
        payload = {
            "schema": "CEUNIA-RECURSIVE-EVOLUTION-CER-1.0",
            "observation_event_ids": [first.event_id, second.event_id, third.event_id],
            "observation_hashes": [first.content_hash, second.content_hash, third.content_hash],
            "meic_observation_hash": sha256_json(assessment.observation),
            "decision": asdict(assessment.decision),
            "execution_performed": False,
            "human_review_required": decision_status in {"human_review", "abstain"},
            "evidence_boundary": (
                "hashes_prove_content_integrity_only_not_truth_authorship_or_external_time"
            ),
        }
        record = {**payload, "cer_sha256": sha256_json(payload)}
        stored = self.memory.store({"record_type": "recursive_evolution_cer", **record})
        if stored is False:
            raise RuntimeError("cer_memory_store_rejected")
        return {
            "observation_chain": [first.to_dict(), second.to_dict(), third.to_dict()],
            "assessment": assessment,
            "cer": record,
            "execution_performed": False,
        }
