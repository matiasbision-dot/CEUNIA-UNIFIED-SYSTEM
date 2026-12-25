"""CEUNIA Learning Signals Ω2.2: read-only pattern and contradiction detection.

Findings are hypotheses for review, never truth claims or automatic policy changes.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import re
import unicodedata

from ceunia.living_memory_engine import LivingMemoryEngine


@dataclass(frozen=True)
class LearningSignal:
    kind: str
    metric_name: str
    memory_ids: tuple[str, ...]
    outcomes: tuple[str, ...]
    evidence_refs: tuple[str, ...]
    explanation: str


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def _parse(record: dict) -> tuple[str, str] | None:
    match = re.match(r"^Experiment (.+?): (positive|negative|neutral) result;", record.get("content", ""))
    if not match:
        return None
    return _normalize(match.group(1)), match.group(2)


class LearningSignals:
    """Deterministic detector over explicitly approved learning candidates."""

    def __init__(self, memory: LivingMemoryEngine):
        if not isinstance(memory, LivingMemoryEngine):
            raise ValueError("memory_must_be_LivingMemoryEngine")
        self.memory = memory

    def analyze(self, *, min_recurrence: int = 2) -> list[LearningSignal]:
        if isinstance(min_recurrence, bool) or not isinstance(min_recurrence, int) or min_recurrence < 2:
            raise ValueError("min_recurrence_must_be_at_least_2")

        records = self.memory.retrieve(
            "Experiment", memory_types=("learning_candidate",),
            statuses=("approved",), limit=10000,
        )
        groups: dict[str, list[tuple[dict, str]]] = defaultdict(list)
        for record in records:
            parsed = _parse(record)
            if parsed:
                metric, outcome = parsed
                groups[metric].append((record, outcome))

        signals: list[LearningSignal] = []
        for metric, items in sorted(groups.items()):
            unique_runs = set()
            for record, _ in items:
                unique_runs.update(record.get("evidence_refs", []))
            ids = tuple(sorted(record["memory_id"] for record, _ in items))
            refs = tuple(sorted(unique_runs))
            outcomes = tuple(sorted({outcome for _, outcome in items}))

            if len(items) >= min_recurrence and len(refs) >= min_recurrence:
                signals.append(LearningSignal(
                    kind="recurrence", metric_name=metric, memory_ids=ids,
                    outcomes=outcomes, evidence_refs=refs,
                    explanation="Repeated approved records share a normalized metric label; this is a recurrence signal, not causal proof.",
                ))
            if "positive" in outcomes and "negative" in outcomes:
                signals.append(LearningSignal(
                    kind="contradiction", metric_name=metric, memory_ids=ids,
                    outcomes=outcomes, evidence_refs=refs,
                    explanation="Approved records report both positive and negative outcomes for the same normalized metric; inspect context, versions, cohorts, and methods.",
                ))
        return signals
