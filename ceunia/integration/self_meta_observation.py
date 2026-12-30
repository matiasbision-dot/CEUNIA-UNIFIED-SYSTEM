"""CEUNIA Ω³ self-observation cycle over PCIAE and Living Memory.

The cycle audits progress claims, observes the audit method, then records a
bounded third-order review of the observer's own assumptions. Records are
persisted as episodes; identified gaps may become unapproved learning candidates.
No permissions or external actions are changed.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Callable, Iterable

from core.recursive_meta_observer import RecursiveMetaObserver
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.self_observation import ProgressClaim, audit_progress_claims


class LivingMemoryObserverStore:
    """Adapt RecursiveMetaObserver's store(data) contract to Ω12 Living Memory."""

    def __init__(self, memory: LivingMemoryEngine):
        if not isinstance(memory, LivingMemoryEngine):
            raise ValueError("memory_must_be_LivingMemoryEngine")
        self.memory = memory

    def store(self, data):
        if not isinstance(data, dict) or data.get("record_type") != "recursive_meta_observation":
            raise ValueError("unsupported_recursive_observation_record")
        content = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return self.memory.store(
            content=content,
            memory_type="episode",
            source="CEUNIA_SELF_OBSERVATION_OMEGA3",
            confidence=1.0,
            tags=("self_observation", "meta_observation", data.get("order", "unknown")),
            evidence_refs=(data["content_hash"],),
            status="observed",
            context="Append-only record of a bounded CEUNIA self-observation cycle.",
        )


def run_self_observation_cycle(
    claims: Iterable[ProgressClaim],
    *,
    memory: LivingMemoryEngine,
    clock: Callable[[], datetime] | None = None,
) -> dict:
    """Run PCIAE → Ω¹ → Ω² → Ω³ and persist every observation.

    This is a structural self-audit. It does not establish the truth of claims;
    it reports whether their declared categories and evidence links are coherent.
    """
    if not isinstance(memory, LivingMemoryEngine):
        raise ValueError("memory_must_be_LivingMemoryEngine")
    audits = audit_progress_claims(claims)
    gaps = [finding for audit in audits for finding in audit.findings]
    structurally_consistent = sum(
        audit.structural_status == "STRUCTURALLY_CONSISTENT" for audit in audits
    )
    observer = RecursiveMetaObserver(
        max_depth=3, memory=LivingMemoryObserverStore(memory), clock=clock
    )
    first = observer.observe(
        subject="CEUNIA progress claims",
        observed_state=json.dumps(
            [{"claim_id": x.claim_id, "type": x.declared_type,
              "status": x.structural_status, "findings": list(x.findings)}
             for x in audits],
            sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ),
        observer_method="PCIAE evidence-aware structural claim audit",
        observer_assumptions=(
            "only supplied claims and evidence references were inspected",
            "structural consistency does not prove factual truth",
        ),
    )
    second = observer.observe(
        subject="PCIAE audit method",
        observed_state=(
            f"claims={len(audits)}; structurally_consistent={structurally_consistent}; "
            f"gaps={len(gaps)}"
        ),
        observer_method="review_scope_selection_and_evidence_coverage",
        observer_assumptions=(
            "unprovided sources remain outside the observation boundary",
            "a syntactically valid reference may still be inaccessible or misleading",
        ),
        meta_observation=(
            "The audit depends on supplied claim declarations and references; "
            "it cannot independently verify external effects in this cycle."
        ),
        parent=first,
    )
    third = observer.observe(
        subject="CEUNIA self-observer model",
        observed_state="bounded, evidence-dependent, non-authorizing observer",
        observer_method="inspect_observer_assumptions_and_blind_spots",
        observer_assumptions=(
            "the observer may omit relevant claims",
            "the audit schema may encode incomplete categories",
            "memory persistence proves record integrity, not claim truth",
        ),
        meta_observation=(
            "The observer examined how its own schema, input boundary and method "
            "shape the resulting account of CEUNIA's progress."
        ),
        self_model=(
            "PCIAE Ω³ v0.1; deterministic structural auditor; "
            "no external verification and no permission-granting authority"
        ),
        parent=second,
    )
    candidate = None
    if gaps:
        candidate_payload = {
            "schema": "CEUNIA_SELF_OBSERVATION_LEARNING_CANDIDATE_V1",
            "source_observation_hash": third.content_hash,
            "claim_count": len(audits),
            "gap_count": len(gaps),
            "findings": gaps,
            "promotion_authorized": False,
            "execution_status": "not_executed",
        }
        candidate = memory.store(
            content=json.dumps(candidate_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False),
            memory_type="learning_candidate",
            source="CEUNIA_SELF_OBSERVATION_OMEGA3",
            confidence=0.5,
            tags=("self_observation", "gap_review", "candidate"),
            evidence_refs=(first.content_hash, second.content_hash, third.content_hash),
            status="candidate",
            context="Unapproved candidate derived from self-audit gaps; human review required.",
        )
    return {
        "schema": "CEUNIA_SELF_OBSERVATION_CYCLE_V1",
        "claim_audits": audits,
        "observation_chain": observer.history(),
        "chain_valid": observer.verify_chain(),
        "memory_valid": memory.verify().get("valid") is True,
        "candidate": candidate,
        "promotion_authorized": False,
        "execution_status": "not_executed",
    }
