"""CEUNIA longitudinal learning review Ω2.3.

Builds an auditable timeline from approved experiment records. It does not
infer causality, statistical significance, or comparability across contexts.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import math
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
    """Parse only complete, well-formed Ω2.1 records; ignore malformed rows."""
    if not isinstance(record, dict):
        return None
    content = record.get("content")
    context = record.get("context")
    memory_id = record.get("memory_id")
    created_at = record.get("created_at")
    refs = record.get("evidence_refs", [])
    if not all(isinstance(value, str) and value.strip()
               for value in (content, context, memory_id, created_at)):
        return None
    if not isinstance(refs, list) or any(
        not isinstance(ref, str) or not ref.strip() for ref in refs
    ):
        return None

    match = re.fullmatch(
        r"Experiment (.+?): (positive|negative|neutral) result; "
        r"baseline=([-+0-9.eE]+); candidate=([-+0-9.eE]+); "
        r"direction=(lower|higher); improvement=([-+0-9.eE]+)\.",
        content,
    )
    if not match or not _normalize(match.group(1)):
        return None
    sample_match = re.search(r"(?:^|; )sample_count=(\d+)(?:;|$)", context)
    if not sample_match:
        return None
    sample_count = int(sample_match.group(1))
    if sample_count < 2:
        return None

    try:
        baseline, candidate, improvement = (
            float(match.group(index)) for index in (3, 4, 6)
        )
        timestamp = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    except (TypeError, ValueError, OverflowError):
        return None
    if not all(math.isfinite(value) for value in (baseline, candidate, improvement)):
        return None
    expected = baseline - candidate if match.group(5) == "lower" else candidate - baseline
    if not math.isclose(improvement, expected, rel_tol=1e-12, abs_tol=1e-12):
        return None
    expected_outcome = "positive" if expected > 0 else "negative" if expected < 0 else "neutral"
    if match.group(2) != expected_outcome:
        return None

    # Canonical UTC ISO strings make the later lexical sort chronological.
    if timestamp.tzinfo is None:
        return None
    created_at = timestamp.astimezone(timezone.utc).isoformat()
    return LearningObservation(
        memory_id=memory_id,
        metric_name=_normalize(match.group(1)),
        outcome=match.group(2),
        baseline=baseline,
        candidate=candidate,
        direction=match.group(5),
        sample_count=sample_count,
        created_at=created_at,
        evidence_refs=tuple(sorted(set(refs))),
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
