"""CEUNIA Ω19: consent-based relational emergence and neogenesis signals.

This module detects candidate collective-capability patterns from explicitly
consented, observed collaboration records. It does not infer affection,
friendship, identity, subjective experience, or social worth.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from collections import defaultdict
from datetime import datetime, timezone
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
        for name, value in (
            ("event_id", self.event_id), ("context_id", self.context_id),
            ("relation_type", self.relation_type), ("outcome", self.outcome),
            ("evidence_ref", self.evidence_ref), ("provenance", self.provenance),
            ("occurred_at", self.occurred_at),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        if self.relation_type not in RELATION_TYPES:
            raise ValueError("unsupported relation_type")
        if self.outcome not in OUTCOMES:
            raise ValueError("unsupported outcome")
        if self.provenance not in PROVENANCE:
            raise ValueError("only observed events are accepted")
        if (not isinstance(self.participant_ids, tuple) or len(self.participant_ids) < 2
                or any(not isinstance(p, str) or not p.strip() for p in self.participant_ids)):
            raise ValueError("at least two distinct participant identifiers are required")
        if len(set(self.participant_ids)) != len(self.participant_ids):
            raise ValueError("duplicate participant identifiers are not allowed")
        if (not isinstance(self.consented_participants, tuple)
                or any(not isinstance(p, str) or not p.strip() for p in self.consented_participants)):
            raise ValueError("consented_participants must be a tuple of nonempty identifiers")
        if len(set(self.consented_participants)) != len(self.consented_participants):
            raise ValueError("duplicate consent records are not allowed")
        if set(self.participant_ids) != set(self.consented_participants):
            raise ValueError("every participant must explicitly consent")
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
        if not isinstance(event, RelationalEvent):
            raise ValueError("event_must_be_RelationalEvent")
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
        if any(
            isinstance(value, bool) or not isinstance(value, int) or value < 1
            for value in (minimum_events, minimum_contexts)
        ):
            raise ValueError("thresholds must be positive integers")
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
            sort_keys=True, separators=(",", ":"), allow_nan=False
        )

    def digest(self) -> str:
        return hashlib.sha256(self.export_json().encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class PartialOverlapSignal:
    """Pairwise overlap signal; participant sets remain separate and opaque."""

    pattern_id: str
    left_event_id: str
    right_event_id: str
    shared_participant_count: int
    left_participant_count: int
    right_participant_count: int
    jaccard_overlap: float
    context_count: int
    elapsed_seconds: float
    status: str
    interpretation: str


def _event_instant(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("occurred_at must include a timezone")
    return parsed.astimezone(timezone.utc)


def detect_partial_overlap_candidates(
    events: Iterable[RelationalEvent],
    *,
    minimum_shared_participants: int = 1,
    maximum_elapsed_seconds: int = 30 * 24 * 60 * 60,
) -> tuple[PartialOverlapSignal, ...]:
    """Find temporally proximate, partially overlapping collaborations.

    This is pairwise evidence, not identity resolution or group clustering.
    Exact participant-set matches are excluded because the existing detector
    already handles those. The output never exposes participant identifiers.
    """
    for name, value in (
        ("minimum_shared_participants", minimum_shared_participants),
        ("maximum_elapsed_seconds", maximum_elapsed_seconds),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")

    items = tuple(events)
    if any(not isinstance(event, RelationalEvent) for event in items):
        raise ValueError("events_must_be_RelationalEvent")
    for event in items:
        event.validate()

    signals = []
    ordered = sorted(items, key=lambda e: (_event_instant(e.occurred_at), e.event_id))
    for index, left in enumerate(ordered):
        left_set = set(left.participant_ids)
        left_time = _event_instant(left.occurred_at)
        for right in ordered[index + 1:]:
            right_time = _event_instant(right.occurred_at)
            elapsed = (right_time - left_time).total_seconds()
            if elapsed > maximum_elapsed_seconds:
                break
            right_set = set(right.participant_ids)
            shared = left_set & right_set
            if not shared or left_set == right_set:
                continue
            if len(shared) < minimum_shared_participants:
                continue
            union_count = len(left_set | right_set)
            overlap = len(shared) / union_count
            event_ids = tuple(sorted((left.event_id, right.event_id)))
            canonical = "|".join(event_ids)
            pattern_id = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]
            signals.append(PartialOverlapSignal(
                pattern_id=pattern_id,
                left_event_id=left.event_id,
                right_event_id=right.event_id,
                shared_participant_count=len(shared),
                left_participant_count=len(left_set),
                right_participant_count=len(right_set),
                jaccard_overlap=overlap,
                context_count=len({left.context_id, right.context_id}),
                elapsed_seconds=elapsed,
                status="PARTIAL_OVERLAP_SIGNAL_REQUIRES_HUMAN_REVIEW",
                interpretation=(
                    "Two observed collaborations share participants within the "
                    "configured time window. Participant sets remain distinct; "
                    "no shared identity, group, causality, or collective capability is inferred."
                ),
            ))
    return tuple(sorted(signals, key=lambda signal: (
        signal.left_event_id, signal.right_event_id
    )))
