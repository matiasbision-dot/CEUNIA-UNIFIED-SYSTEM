"""CEUNIA longitudinal learning review Ω2.3.

Builds an auditable timeline from approved experiment records. It does not
infer causality, statistical significance, or comparability across contexts.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata

from ceunia.living_memory_engine import LivingMemoryEngine


@dataclass(frozen=True)
class LearningObservation:
    memory_id: str
    metric_name: str
    outcome: str
    baseline: float
    candidate: float
    direction: str
    sample_count: int
    created_at: str
    evidence_refs: tuple[str, ...]
    context: str


@dataclass(frozen=True)
class LongitudinalReview:
    metric_name: str
    observations: tuple[LearningObservation, ...]
    outcome_sequence: tuple[str, ...]
    outcome_changed: bool
    evidence_refs: tuple[str, ...]
    limitations: tuple[str, ...]


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def _observation(record: dict) -> LearningObservation | None:
    match = re.match(
        r"^Experiment (.+?): (positive|negative|neutral) result; "
        r"baseline=([-+0-9.eE]+); candidate=([-+0-9.eE]+); direction=(lower|higher);",
        record.get("content", ""),
    )
    if not match:
        return None
    context = record.get("context", "")
    sample_match = re.search(r"(?:^|; )sample_count=(\d+)(?:;|$)", context)
    if not sample_match:
        return None
    return LearningObservation(
        memory_id=record["memory_id"],
        metric_name=_normalize(match.group(1)),
        outcome=match.group(2),
        baseline=float(match.group(3)),
        candidate=float(match.group(4)),
        direction=match.group(5),
        sample_count=int(sample_match.group(1)),
        created_at=record["created_at"],
        evidence_refs=tuple(sorted(set(record.get("evidence_refs", [])))),
        context=context,
    )


class LongitudinalLearning:
    """Read-only longitudinal summaries over approved experiment memories."""

    def __init__(self, memory: LivingMemoryEngine):
        if not isinstance(memory, LivingMemoryEngine):
            raise ValueError("memory_must_be_LivingMemoryEngine")
        self.memory = memory

    def review(self, *, metric_name: str | None = None, limit: int = 10000) -> list[LongitudinalReview]:
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError("limit_must_be_positive_integer")
        if metric_name is not None and (not isinstance(metric_name, str) or not metric_name.strip()):
            raise ValueError("metric_name_must_be_nonempty")
        records = self.memory.retrieve(
            "Experiment", memory_types=("learning_candidate",),
            statuses=("approved",), limit=limit,
        )
        grouped: dict[str, list[LearningObservation]] = {}
        for record in records:
            item = _observation(record)
            if item is None:
                continue
            if metric_name is not None and item.metric_name != _normalize(metric_name):
                continue
            grouped.setdefault(item.metric_name, []).append(item)

        reviews = []
        for metric, observations in sorted(grouped.items()):
            observations.sort(key=lambda item: (item.created_at, item.memory_id))
            sequence = tuple(item.outcome for item in observations)
            reviews.append(LongitudinalReview(
                metric_name=metric,
                observations=tuple(observations),
                outcome_sequence=sequence,
                outcome_changed=len(set(sequence)) > 1,
                evidence_refs=tuple(sorted({ref for item in observations for ref in item.evidence_refs})),
                limitations=(
                    "Records are ordered by their local creation timestamps; this is not an independent trusted timestamp.",
                    "Matching metric labels do not establish matching units, cohorts, versions, or experimental protocols.",
                    "Outcome changes are descriptive signals, not causal or statistical conclusions.",
                ),
            ))
        return reviews
