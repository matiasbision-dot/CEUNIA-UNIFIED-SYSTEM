"""CEUNIA Learning Engine Ω2.1: evidence-gated experiment evaluation.

This module turns measured comparisons into reviewable learning candidates.
It never approves knowledge or changes runtime policy automatically.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Sequence

from ceunia.living_memory_engine import LivingMemoryEngine


@dataclass(frozen=True)
class LearningAssessment:
    outcome: str
    metric_name: str
    direction: str
    baseline: float
    candidate: float
    absolute_improvement: float
    relative_improvement_pct: float | None
    sample_count: int
    evidence_refs: tuple[str, ...]
    memory_id: str
    status: str = "candidate"
    approved: bool = False


class LearningEngine:
    """Evidence gate for measured experiments over CEUNIA Living Memory."""

    def __init__(self, memory: LivingMemoryEngine):
        if not isinstance(memory, LivingMemoryEngine):
            raise ValueError("memory_must_be_LivingMemoryEngine")
        self.memory = memory

    @staticmethod
    def _finite_number(value: float, field: str) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field}_must_be_numeric")
        number = float(value)
        if not isfinite(number):
            raise ValueError(f"{field}_must_be_finite")
        return number

    def assess_experiment(
        self,
        *,
        metric_name: str,
        baseline: float,
        candidate: float,
        direction: str,
        sample_count: int,
        evidence_refs: Sequence[str],
        source: str = "CEUNIA Learning Engine Ω2.1",
        tags: Sequence[str] = (),
    ) -> LearningAssessment:
        if not isinstance(metric_name, str) or not metric_name.strip():
            raise ValueError("metric_name_required")
        if direction not in {"lower", "higher"}:
            raise ValueError("direction_must_be_lower_or_higher")
        baseline = self._finite_number(baseline, "baseline")
        candidate = self._finite_number(candidate, "candidate")
        if isinstance(sample_count, bool) or not isinstance(sample_count, int) or sample_count < 2:
            raise ValueError("sample_count_must_be_at_least_2")
        if not isinstance(evidence_refs, (list, tuple)):
            raise ValueError("evidence_refs_must_be_a_sequence")
        refs = tuple(dict.fromkeys(
            ref.strip() for ref in evidence_refs
            if isinstance(ref, str) and ref.strip()
        ))
        if len(refs) < 2:
            raise ValueError("at_least_two_evidence_refs_required")

        delta = baseline - candidate if direction == "lower" else candidate - baseline
        outcome = "positive" if delta > 0 else "negative" if delta < 0 else "neutral"
        relative = None if baseline == 0 else (delta / abs(baseline)) * 100.0
        description = (
            f"Experiment {metric_name.strip()}: {outcome} result; "
            f"baseline={baseline}; candidate={candidate}; "
            f"direction={direction}; improvement={delta}."
        )
        record = self.memory.store(
            content=description,
            memory_type="learning_candidate",
            source=source,
            confidence=0.5,
            tags=tuple(dict.fromkeys(("learning", "experiment", outcome, *tags))),
            evidence_refs=refs,
            context=(
                f"sample_count={sample_count}; metric={metric_name.strip()}; "
                f"relative_improvement_pct={relative}"
            ),
        )
        return LearningAssessment(
            outcome=outcome,
            metric_name=metric_name.strip(),
            direction=direction,
            baseline=baseline,
            candidate=candidate,
            absolute_improvement=delta,
            relative_improvement_pct=relative,
            sample_count=sample_count,
            evidence_refs=refs,
            memory_id=record["memory_id"],
        )

    def review(
        self,
        memory_id: str,
        *,
        reviewer: str,
        decision: str,
        rationale: str,
        evidence_refs: Sequence[str],
    ) -> dict:
        """Explicit human review; approval is never inferred from a score."""
        if not isinstance(evidence_refs, (list, tuple)):
            raise ValueError("evidence_refs_must_be_a_sequence")
        refs = tuple(dict.fromkeys(
            ref.strip() for ref in evidence_refs
            if isinstance(ref, str) and ref.strip()
        ))
        if len(refs) < 2:
            raise ValueError("at_least_two_review_evidence_refs_required")
        if decision == "approve":
            return self.memory.consolidate(
                memory_id, reviewer=reviewer, rationale=rationale,
                evidence_refs=refs,
            )
        if decision in {"quarantine", "deprecate"}:
            return self.memory.evaluate(
                memory_id, reviewer=reviewer, decision=decision,
                rationale=rationale, evidence_refs=refs,
            )
        raise ValueError("decision_must_be_approve_quarantine_or_deprecate")
