"""CEUNIA Ω19: consent-based relational emergence and neogenesis signals.

This module detects candidate collective-capability patterns from explicitly
consented, observed collaboration records. It does not infer affection,
friendship, identity, subjective experience, or social worth.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from collections import defaultdict
from datetime import datetime
from typing import Iterable
import hashlib
import json

RELATION_TYPES = {"collaboration", "co_learning", "co_creation", "mutual_support"}
OUTCOMES = {"shared_artifact", "capability_demonstrated", "inconclusive"}
PROVENANCE = {"observed"}


@dataclass(frozen=True)
class RelationalEvent:
    event_id: str
    occurred_at: str
    participant_ids: tuple[str, ...]
    relation_type: str
    context_id: str
    outcome: str
    evidence_ref: str
    consented_participants: tuple[str, ...]
    provenance: str = "observed"

    def validate(self) -> None:
        if not self.event_id.strip() or not self.context_id.strip():
            raise ValueError("event_id and context_id are required")
        if self.relation_type not in RELATION_TYPES:
            raise ValueError("unsupported relation_type")
        if self.outcome not in OUTCOMES:
            raise ValueError("unsupported outcome")
        if self.provenance not in PROVENANCE:
            raise ValueError("only observed events are accepted")
        if len(set(self.participant_ids)) < 2 or any(not p.strip() for p in self.participant_ids):
            raise ValueError("at least two distinct participant identifiers are required")
        if set(self.participant_ids) != set(self.consented_participants):
            raise ValueError("every participant must explicitly consent")
        if not self.evidence_ref.strip():
            raise ValueError("evidence_ref is required")
        parsed = datetime.fromisoformat(self.occurred_at.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("occurred_at must include a timezone")


@dataclass(frozen=True)
class NeogenesisSignal:
    group_key: str
    observed_events: int
    distinct_contexts: int
    supported_outcomes: int
    status: str
    interpretation: str


class RelationalNeogenesisLedger:
    """Append-only in-memory ledger; caller owns durable storage and access control."""

    def __init__(self) -> None:
        self._events: list[RelationalEvent] = []
        self._ids: set[str] = set()

    @property
    def events(self) -> tuple[RelationalEvent, ...]:
        return tuple(self._events)

    def append(self, event: RelationalEvent) -> None:
        event.validate()
        if event.event_id in self._ids:
            raise ValueError("duplicate event_id")
        self._events.append(event)
        self._ids.add(event.event_id)

    @staticmethod
    def _group_key(participants: Iterable[str]) -> str:
        canonical = "|".join(sorted(set(participants)))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]

    def detect_candidates(
        self, *, minimum_events: int = 3, minimum_contexts: int = 2
    ) -> tuple[NeogenesisSignal, ...]:
        if minimum_events < 1 or minimum_contexts < 1:
            raise ValueError("thresholds must be >= 1")
        groups: dict[str, list[RelationalEvent]] = defaultdict(list)
        for event in self._events:
            groups[self._group_key(event.participant_ids)].append(event)

        signals = []
        for key, events in sorted(groups.items()):
            contexts = {e.context_id for e in events}
            supported = sum(
                e.outcome in {"shared_artifact", "capability_demonstrated"}
                for e in events
            )
            eligible = (
                len(events) >= minimum_events
                and len(contexts) >= minimum_contexts
                and supported >= minimum_events
            )
            signals.append(NeogenesisSignal(
                group_key=key,
                observed_events=len(events),
                distinct_contexts=len(contexts),
                supported_outcomes=supported,
                status="NEOGENESIS_CANDIDATE_REQUIRES_HUMAN_REVIEW" if eligible
                       else "INSUFFICIENT_OR_INCONCLUSIVE_RELATIONAL_EVIDENCE",
                interpretation=(
                    "A recurring collective-capability pattern may be present; "
                    "participant review and contextual validation are required."
                    if eligible else
                    "The available records do not meet the exploratory evidence threshold."
                ),
            ))
        return tuple(signals)

    def export_json(self) -> str:
        return json.dumps(
            [asdict(e) for e in self._events],
            sort_keys=True, separators=(",", ":")
        )

    def digest(self) -> str:
        return hashlib.sha256(self.export_json().encode("utf-8")).hexdigest()
