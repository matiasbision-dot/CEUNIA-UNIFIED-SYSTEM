"""Continuous NEOGENESIS runtime with a traceable Punto Albedrío checkpoint.

Experimental append-only event model. It records observations, hypotheses,
evaluations, decisions and outcomes. Punto Albedrío records a recommendation;
it never executes the proposed action.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Callable, Iterable

GENESIS_HASH = "0" * 64


class EvidenceLevel(str, Enum):
    PROVISIONAL = "provisional"
    VERIFIED = "verified"
    NEGATIVE = "negative"
    UNKNOWN = "unknown"


class EvolutionDecision(str, Enum):
    CONTINUE = "continue"
    TRANSFORM = "transform"
    WAIT = "wait"
    STOP = "stop"


class PAInitiative(str, Enum):
    """Observable initiator attribution for a Punto Albedrío checkpoint."""
    HUMAN = "human"
    AI = "ai"
    HYBRID = "hybrid"
    SYSTEM = "system"
    UNKNOWN = "unknown"


class EventKind(str, Enum):
    OBSERVATION = "observation"
    HYPOTHESIS = "hypothesis"
    EVALUATION = "evaluation"
    PUNTO_ALBEDRIO = "punto_albedrio"
    ACTION_RESULT = "action_result"


@dataclass(frozen=True)
class EvolutionEvent:
    event_id: str
    occurred_at: str
    kind: str
    content: str
    evidence_level: str
    evidence_refs: tuple[str, ...]
    previous_hash: str
    basis_hash: str
    digest: str


def _parse_timestamp(value: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("occurred_at must be a non-empty ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("occurred_at must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("occurred_at must include a timezone")
    return parsed.astimezone(timezone.utc)


def _timestamp(value: str) -> str:
    return _parse_timestamp(value).isoformat().replace("+00:00", "Z")


def _canonical_hash(fields: dict) -> str:
    payload = json.dumps(fields, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class NeogenesisRuntime:
    """Append-only, hash-chained evolution log with chronological PA checkpoints."""

    def __init__(self, event_sink: Callable[[EvolutionEvent, int], None] | None = None) -> None:
        if event_sink is not None and not callable(event_sink):
            raise ValueError("event_sink_must_be_callable")
        self._events: list[EvolutionEvent] = []
        self._ids: set[str] = set()
        self._event_sink = event_sink

    def attach_event_sink(
        self,
        event_sink: Callable[[EvolutionEvent, int], None],
        *,
        replay_existing: bool = False,
    ) -> None:
        """Attach a durable event sink; existing events are replayed only when requested."""
        if not callable(event_sink):
            raise ValueError("event_sink_must_be_callable")
        if self._event_sink is not None and self._event_sink != event_sink:
            raise ValueError("event_sink_already_attached")
        if replay_existing:
            for sequence, event in enumerate(self._events):
                event_sink(event, sequence)
        self._event_sink = event_sink

    @property
    def events(self) -> tuple[EvolutionEvent, ...]:
        return tuple(self._events)

    @property
    def head_hash(self) -> str:
        return self._events[-1].digest if self._events else GENESIS_HASH

    def record(self, *, event_id: str, occurred_at: str,
               kind: EventKind | str, content: str,
               evidence_level: EvidenceLevel | str = EvidenceLevel.UNKNOWN,
               evidence_refs: Iterable[str] = ()) -> EvolutionEvent:
        if not isinstance(event_id, str) or not event_id or event_id != event_id.strip():
            raise ValueError("event_id must be non-empty and have no surrounding whitespace")
        if event_id in self._ids:
            raise ValueError("event_id must be unique")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("content is required")
        kind_value = kind.value if isinstance(kind, EventKind) else str(kind)
        if kind_value not in {item.value for item in EventKind}:
            raise ValueError("unsupported event kind")
        level_value = evidence_level.value if isinstance(evidence_level, EvidenceLevel) else str(evidence_level)
        if level_value not in {item.value for item in EvidenceLevel}:
            raise ValueError("unsupported evidence level")
        if isinstance(evidence_refs, (str, bytes)):
            raise ValueError("evidence_refs_must_be_iterable_of_strings")
        try:
            refs = tuple(evidence_refs)
        except TypeError as exc:
            raise ValueError("evidence_refs_must_be_iterable_of_strings") from exc
        if any(not isinstance(ref, str) or not ref.strip() for ref in refs):
            raise ValueError("evidence references must be nonempty strings")

        timestamp = _timestamp(occurred_at)
        instant = _parse_timestamp(timestamp)
        if self._events and instant < _parse_timestamp(self._events[-1].occurred_at):
            raise ValueError("occurred_at must be monotonic; events cannot be appended out of chronological order")

        previous = self.head_hash
        fields = {
            "event_id": event_id,
            "occurred_at": timestamp,
            "kind": kind_value,
            "content": content,
            "evidence_level": level_value,
            "evidence_refs": refs,
            "previous_hash": previous,
            "basis_hash": previous,
        }
        digest = _canonical_hash(fields)
        event = EvolutionEvent(**fields, digest=digest)
        # Persist before mutating the in-memory chain. A sink failure blocks the append.
        if self._event_sink is not None:
            self._event_sink(event, len(self._events))
        self._events.append(event)
        self._ids.add(event_id)
        return event

    def observe(self, *, event_id: str, occurred_at: str, content: str,
                evidence_level: EvidenceLevel | str = EvidenceLevel.PROVISIONAL,
                evidence_refs: Iterable[str] = ()) -> EvolutionEvent:
        return self.record(event_id=event_id, occurred_at=occurred_at,
                           kind=EventKind.OBSERVATION, content=content,
                           evidence_level=evidence_level, evidence_refs=evidence_refs)

    def hypothesize(self, *, event_id: str, occurred_at: str, content: str,
                    evidence_refs: Iterable[str] = ()) -> EvolutionEvent:
        return self.record(event_id=event_id, occurred_at=occurred_at,
                           kind=EventKind.HYPOTHESIS, content=content,
                           evidence_level=EvidenceLevel.UNKNOWN, evidence_refs=evidence_refs)

    def evaluate(self, *, event_id: str, occurred_at: str, content: str,
                 evidence_level: EvidenceLevel | str,
                 evidence_refs: Iterable[str] = ()) -> EvolutionEvent:
        return self.record(event_id=event_id, occurred_at=occurred_at,
                           kind=EventKind.EVALUATION, content=content,
                           evidence_level=evidence_level, evidence_refs=evidence_refs)

    def punto_albedrio(self, *, event_id: str, occurred_at: str,
                       decision: EvolutionDecision | str, rationale: str,
                       evidence_refs: Iterable[str] = (),
                       initiator: PAInitiative | str = PAInitiative.UNKNOWN,
                       trigger: str = "unspecified",
                       alternatives: Iterable[str] = ()) -> EvolutionEvent:
        """Record an attributable PA checkpoint; it never grants permission or executes."""
        decision_value = decision.value if isinstance(decision, EvolutionDecision) else str(decision)
        if decision_value not in {item.value for item in EvolutionDecision}:
            raise ValueError("unsupported Punto Albedrío decision")
        initiator_value = initiator.value if isinstance(initiator, PAInitiative) else str(initiator)
        if initiator_value not in {item.value for item in PAInitiative}:
            raise ValueError("unsupported Punto Albedrío initiator")
        if not isinstance(rationale, str) or not rationale.strip():
            raise ValueError("Punto Albedrío rationale is required")
        if not isinstance(trigger, str) or not trigger.strip():
            raise ValueError("Punto Albedrío trigger is required")
        if isinstance(alternatives, (str, bytes)):
            raise ValueError("Punto Albedrío alternatives must be an iterable of strings")
        try:
            alternatives_value = tuple(alternatives)
        except TypeError as exc:
            raise ValueError("Punto Albedrío alternatives must be an iterable of strings") from exc
        if any(not isinstance(item, str) or not item.strip() for item in alternatives_value):
            raise ValueError("Punto Albedrío alternatives must contain nonempty strings")
        payload = {
            "decision": decision_value,
            "rationale": rationale,
            "initiator": initiator_value,
            "trigger": trigger.strip(),
            "alternatives": list(alternatives_value),
            "authorization_status": "not_granted",
            "execution_status": "not_executed",
        }
        return self.record(
            event_id=event_id, occurred_at=occurred_at,
            kind=EventKind.PUNTO_ALBEDRIO,
            content=json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False),
            evidence_level=EvidenceLevel.UNKNOWN, evidence_refs=evidence_refs,
        )

    def recommend_potentiation(self, *, event_id: str, occurred_at: str,
                               context: str, candidates: Iterable,
                               initiator: PAInitiative | str = PAInitiative.UNKNOWN):
        """Evaluate contextual Potercia evidence and append a non-authorizing PA checkpoint.

        Candidate evidence is caller-supplied and must represent comparable OOS
        measurements. This method records a recommendation only; it never applies
        a configuration, grants permission, or executes an action.
        """
        from .contextual_potentiator import (
            CandidateEvidence, Recommendation, select_configuration,
        )

        items = tuple(candidates)
        if any(not isinstance(item, CandidateEvidence) for item in items):
            raise ValueError("candidates_must_be_candidate_evidence")
        selection = select_configuration(items, context=context)
        decision_map = {
            Recommendation.POTENTIATE: EvolutionDecision.TRANSFORM,
            Recommendation.KEEP_BASELINE: EvolutionDecision.CONTINUE,
            Recommendation.WAIT_FOR_EVIDENCE: EvolutionDecision.WAIT,
        }
        rationale = json.dumps({
            "component": "contextual_potentiator_omega2",
            "recommendation": selection.recommendation.value,
            "candidate_name": selection.candidate_name,
            "context": selection.context,
            "relative_gain": selection.relative_gain,
            "reasons": list(selection.reasons),
            "authorization_status": selection.authorization_status,
            "execution_status": selection.execution_status,
        }, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        alternatives = ("keep_baseline", "apply_candidate_after_separate_authorization")
        event = self.punto_albedrio(
            event_id=event_id,
            occurred_at=occurred_at,
            decision=decision_map[selection.recommendation],
            rationale=rationale,
            initiator=initiator,
            trigger="contextual_potentiator_omega2",
            alternatives=alternatives,
            evidence_refs=selection.evidence_refs,
        )
        return selection, event

    def record_action_result(self, *, event_id: str, occurred_at: str,
                             content: str, evidence_level: EvidenceLevel | str,
                             evidence_refs: Iterable[str] = ()) -> EvolutionEvent:
        """Record an externally executed result; this method does not execute actions."""
        return self.record(event_id=event_id, occurred_at=occurred_at,
                           kind=EventKind.ACTION_RESULT, content=content,
                           evidence_level=evidence_level, evidence_refs=evidence_refs)

    def verify_chain(self) -> bool:
        previous = GENESIS_HASH
        seen: set[str] = set()
        previous_instant: datetime | None = None
        for event in self._events:
            if (not event.event_id or event.event_id != event.event_id.strip()
                    or event.event_id in seen
                    or event.previous_hash != previous
                    or event.basis_hash != previous):
                return False
            try:
                instant = _parse_timestamp(event.occurred_at)
            except ValueError:
                return False
            if previous_instant is not None and instant < previous_instant:
                return False
            fields = asdict(event)
            digest = fields.pop("digest")
            if _canonical_hash(fields) != digest:
                return False
            previous = digest
            previous_instant = instant
            seen.add(event.event_id)
        return True

    def export_jsonl(self) -> str:
        return "\n".join(json.dumps(asdict(event), sort_keys=True,
                                     separators=(",", ":"), ensure_ascii=False, allow_nan=False)
                         for event in self._events)
