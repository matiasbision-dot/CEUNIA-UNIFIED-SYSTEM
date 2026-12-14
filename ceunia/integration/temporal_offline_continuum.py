"""CEUNIA temporal references and offline continuity substrate.

Separates physical timestamps, organic observations, astronomical anchors and
informational ordering. Offline events are hash-chained locally; synchronization
is planned, never silently merged or executed.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Mapping, Iterable
import hashlib
import json
import uuid


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _json_object(value: Mapping[str, Any]) -> dict[str, Any]:
    try:
        result = json.loads(json.dumps(dict(value), sort_keys=True, separators=(",", ":")))
    except (TypeError, ValueError) as exc:
        raise ValueError("payload_must_be_json_object") from exc
    if not isinstance(result, dict):
        raise ValueError("payload_must_be_json_object")
    return result


def _hash(value: Mapping[str, Any]) -> str:
    raw = json.dumps(_json_object(value), sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class TemporalDomain(str, Enum):
    PHYSICAL = "PHYSICAL"
    ORGANIC = "ORGANIC"
    ASTRONOMICAL = "ASTRONOMICAL"
    INFORMATIONAL = "INFORMATIONAL"


@dataclass(frozen=True)
class TemporalReference:
    """A timestamped observation with explicit domain, source and uncertainty."""

    reference_id: str
    domain: TemporalDomain
    observed_at: datetime
    source: str
    uncertainty_seconds: float
    value: Mapping[str, Any]

    def validate(self) -> None:
        if not self.reference_id or not self.source:
            raise ValueError("reference_id_and_source_required")
        _utc(self.observed_at, "observed_at")
        if self.uncertainty_seconds < 0:
            raise ValueError("uncertainty_cannot_be_negative")
        _json_object(self.value)
        if self.domain == TemporalDomain.ORGANIC and not self.value:
            raise ValueError("organic_reference_requires_observation")
        if self.domain == TemporalDomain.ASTRONOMICAL and "event" not in self.value:
            raise ValueError("astronomical_reference_requires_event_label")


@dataclass(frozen=True)
class LogicalClock:
    device_id: str
    tick: int = 0

    def __post_init__(self) -> None:
        if not self.device_id or self.tick < 0:
            raise ValueError("valid_device_id_and_nonnegative_tick_required")

    def next(self, observed_remote_tick: int | None = None) -> "LogicalClock":
        if observed_remote_tick is not None and observed_remote_tick < 0:
            raise ValueError("remote_tick_cannot_be_negative")
        return LogicalClock(self.device_id, max(self.tick, observed_remote_tick or 0) + 1)


@dataclass(frozen=True)
class OfflineEvent:
    event_id: str
    device_id: str
    sequence: int
    logical_tick: int
    entity_id: str
    base_version: int
    event_type: str
    occurred_at: datetime
    payload: Mapping[str, Any]
    previous_hash: str
    event_hash: str


class SyncDisposition(str, Enum):
    READY_FOR_REVIEW = "READY_FOR_REVIEW"
    ALREADY_PRESENT = "ALREADY_PRESENT"
    CONFLICT_REQUIRES_REVIEW = "CONFLICT_REQUIRES_REVIEW"


@dataclass(frozen=True)
class SyncItem:
    event_id: str
    entity_id: str
    disposition: SyncDisposition
    reason: str


class OfflineContinuum:
    """Append-only local event journal with explicit, non-mutating sync planning."""

    GENESIS = "0" * 64

    def __init__(self, *, device_id: str) -> None:
        if not device_id:
            raise ValueError("device_id_required")
        self.device_id = device_id
        self._clock = LogicalClock(device_id)
        self._events: list[OfflineEvent] = []
        self._event_ids: set[str] = set()

    @property
    def events(self) -> tuple[OfflineEvent, ...]:
        return tuple(self._events)

    @property
    def logical_tick(self) -> int:
        return self._clock.tick

    def observe_remote_tick(self, remote_tick: int) -> int:
        self._clock = self._clock.next(remote_tick)
        return self._clock.tick

    def append(
        self, *, entity_id: str, base_version: int, event_type: str,
        payload: Mapping[str, Any], occurred_at: datetime,
        event_id: str | None = None,
    ) -> OfflineEvent:
        if not entity_id or not event_type:
            raise ValueError("entity_id_and_event_type_required")
        if base_version < 0:
            raise ValueError("base_version_cannot_be_negative")
        stamp = _utc(occurred_at, "occurred_at")
        normalized = _json_object(payload)
        identifier = event_id or str(uuid.uuid4())
        if identifier in self._event_ids:
            raise ValueError("duplicate_local_event_id")
        self._clock = self._clock.next()
        sequence = len(self._events) + 1
        previous = self._events[-1].event_hash if self._events else self.GENESIS
        body = {
            "event_id": identifier, "device_id": self.device_id,
            "sequence": sequence, "logical_tick": self._clock.tick,
            "entity_id": entity_id, "base_version": base_version,
            "event_type": event_type, "occurred_at": stamp.isoformat(),
            "payload": normalized, "previous_hash": previous,
        }
        event = OfflineEvent(
            identifier, self.device_id, sequence, self._clock.tick, entity_id,
            base_version, event_type, stamp, normalized, previous, _hash(body),
        )
        self._events.append(event)
        self._event_ids.add(identifier)
        return event

    def verify_chain(self) -> bool:
        previous = self.GENESIS
        for sequence, event in enumerate(self._events, start=1):
            body = {
                "event_id": event.event_id, "device_id": event.device_id,
                "sequence": sequence, "logical_tick": event.logical_tick,
                "entity_id": event.entity_id, "base_version": event.base_version,
                "event_type": event.event_type, "occurred_at": event.occurred_at.isoformat(),
                "payload": _json_object(event.payload), "previous_hash": previous,
            }
            if event.sequence != sequence or event.previous_hash != previous or event.event_hash != _hash(body):
                return False
            previous = event.event_hash
        return True

    def prepare_sync(
        self, *, remote_event_ids: Iterable[str],
        remote_entity_versions: Mapping[str, int],
    ) -> tuple[SyncItem, ...]:
        """Classify local events for review; does not transmit or merge anything."""
        known = set(remote_event_ids)
        result: list[SyncItem] = []
        for event in self._events:
            if event.event_id in known:
                result.append(SyncItem(
                    event.event_id, event.entity_id, SyncDisposition.ALREADY_PRESENT,
                    "remote_event_id_already_present",
                ))
                continue
            remote_version = remote_entity_versions.get(event.entity_id, 0)
            if remote_version != event.base_version:
                result.append(SyncItem(
                    event.event_id, event.entity_id, SyncDisposition.CONFLICT_REQUIRES_REVIEW,
                    f"base_version_{event.base_version}_does_not_match_remote_{remote_version}",
                ))
            else:
                result.append(SyncItem(
                    event.event_id, event.entity_id, SyncDisposition.READY_FOR_REVIEW,
                    "version_matches_no_automatic_merge",
                ))
        return tuple(result)


def classify_temporal_references(
    references: Iterable[TemporalReference],
) -> dict[TemporalDomain, tuple[TemporalReference, ...]]:
    """Group validated references without collapsing unlike clocks into one scalar."""
    grouped: dict[TemporalDomain, list[TemporalReference]] = {domain: [] for domain in TemporalDomain}
    for reference in references:
        reference.validate()
        grouped[reference.domain].append(reference)
    return {domain: tuple(items) for domain, items in grouped.items()}
