"""Scalable, deterministic primitives for CEUNIA MetaTiempo Ω / TICE.

This module generates declared sequence families, aligns them safely, validates
sourced equinox anchors, and aggregates observable interaction windows. It does
not infer physical causation, prediction, subjective experience, or hidden
model-compute telemetry.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import isfinite
from typing import Iterable, Sequence


BINARY_DOUBLING = (1, 2, 4, 8, 16, 32, 64)
TESLA_FIBONACCI = (3, 6, 9, 15, 24, 39, 63)


def _positive_int(value: int, field: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field}_must_be_positive_integer")


def generate_doubling(seed: int = 1, count: int = 7) -> tuple[int, ...]:
    """Generate a doubling sequence for any requested positive length."""
    _positive_int(seed, "seed")
    _positive_int(count, "count")
    values = [seed]
    for _ in range(count - 1):
        values.append(values[-1] * 2)
    return tuple(values)


def generate_additive_recurrence(
    first: int = 3, second: int = 6, count: int = 7
) -> tuple[int, ...]:
    """Generate a two-seed Fibonacci-type additive recurrence."""
    _positive_int(first, "first_seed")
    _positive_int(second, "second_seed")
    _positive_int(count, "count")
    values = [first]
    if count == 1:
        return tuple(values)
    values.append(second)
    for _ in range(count - 2):
        values.append(values[-1] + values[-2])
    return tuple(values)


@dataclass(frozen=True)
class TICECoordinate:
    index: int
    binary_value: int
    additive_value: int

    @property
    def difference(self) -> int:
        return self.binary_value - self.additive_value

    @property
    def ratio(self) -> float:
        return self.binary_value / self.additive_value


def pair_sequences(
    binary: Sequence[int], additive: Sequence[int]
) -> tuple[TICECoordinate, ...]:
    """Pair equal-length sequences; reject silent truncation or invalid values."""
    if len(binary) != len(additive):
        raise ValueError("sequence_lengths_must_match")
    if not binary:
        raise ValueError("sequences_cannot_be_empty")
    for value in (*binary, *additive):
        _positive_int(value, "sequence_value")
    return tuple(
        TICECoordinate(index, left, right)
        for index, (left, right) in enumerate(zip(binary, additive), start=1)
    )


def canonical_coordinates() -> tuple[TICECoordinate, ...]:
    """Return canonical CEUNIA 7-pair reference coordinates."""
    return pair_sequences(BINARY_DOUBLING, TESLA_FIBONACCI)


@dataclass(frozen=True)
class EquinoxAnchor:
    event_id: str
    event: str
    occurred_at: datetime
    source: str
    uncertainty_seconds: float

    def validate(self) -> None:
        if (not isinstance(self.event_id, str) or not self.event_id.strip()
                or not isinstance(self.source, str) or not self.source.strip()):
            raise ValueError("event_id_and_source_required")
        if not isinstance(self.event, str) or self.event not in {"march_equinox", "september_equinox"}:
            raise ValueError("unsupported_equinox_event")
        if (
            not isinstance(self.occurred_at, datetime)
            or self.occurred_at.tzinfo is None
            or self.occurred_at.utcoffset() is None
        ):
            raise ValueError("equinox_timestamp_must_be_timezone_aware")
        if (
            isinstance(self.uncertainty_seconds, bool)
            or not isinstance(self.uncertainty_seconds, (int, float))
            or not isfinite(self.uncertainty_seconds)
            or self.uncertainty_seconds < 0
        ):
            raise ValueError("uncertainty_must_be_finite_nonnegative_number")

    @property
    def occurred_at_utc(self) -> datetime:
        self.validate()
        return self.occurred_at.astimezone(timezone.utc)

    def offset_from(self, instant: datetime) -> float:
        """Signed seconds from this anchor to an aware instant."""
        self.validate()
        if (not isinstance(instant, datetime)
                or instant.tzinfo is None or instant.utcoffset() is None):
            raise ValueError("comparison_timestamp_must_be_timezone_aware")
        return (instant.astimezone(timezone.utc) - self.occurred_at_utc).total_seconds()


def validate_anchor_set(
    anchors: Iterable[EquinoxAnchor],
) -> tuple[EquinoxAnchor, ...]:
    """Validate, de-duplicate by event ID, and chronologically order anchors."""
    validated = tuple(anchors)
    seen: set[str] = set()
    for anchor in validated:
        if not isinstance(anchor, EquinoxAnchor):
            raise ValueError("anchors_must_be_equinox_anchor_instances")
        anchor.validate()
        if anchor.event_id in seen:
            raise ValueError("duplicate_equinox_event_id")
        seen.add(anchor.event_id)
    return tuple(sorted(validated, key=lambda item: item.occurred_at_utc))


@dataclass(frozen=True)
class InteractionTemporalMetrics:
    elapsed_seconds: float
    word_count: int
    state_transition_count: int
    learning_event_count: int

    def validate(self) -> None:
        if (
            isinstance(self.elapsed_seconds, bool)
            or not isinstance(self.elapsed_seconds, (int, float))
            or not isfinite(self.elapsed_seconds)
            or self.elapsed_seconds <= 0
        ):
            raise ValueError("elapsed_seconds_must_be_finite_positive_number")
        for name, value in (
            ("word_count", self.word_count),
            ("state_transition_count", self.state_transition_count),
            ("learning_event_count", self.learning_event_count),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name}_must_be_nonnegative_integer")

    @property
    def words_per_minute(self) -> float:
        self.validate()
        return self.word_count * 60.0 / self.elapsed_seconds

    @property
    def state_transitions_per_minute(self) -> float:
        self.validate()
        return self.state_transition_count * 60.0 / self.elapsed_seconds

    @property
    def learning_events_per_minute(self) -> float:
        self.validate()
        return self.learning_event_count * 60.0 / self.elapsed_seconds

    @property
    def state_transitions_per_100_words(self) -> float:
        self.validate()
        return (
            self.state_transition_count * 100.0 / self.word_count
            if self.word_count
            else 0.0
        )


def aggregate_interactions(
    windows: Iterable[InteractionTemporalMetrics],
) -> InteractionTemporalMetrics:
    """Aggregate non-overlapping windows by summing their observable totals.

    Callers must not pass overlapping windows, or elapsed time will be double
    counted. This function does not infer whether a learning event was valid.
    """
    items = tuple(windows)
    if not items:
        raise ValueError("at_least_one_window_required")
    for item in items:
        if not isinstance(item, InteractionTemporalMetrics):
            raise ValueError("windows_must_be_interaction_temporal_metrics")
        item.validate()
    return InteractionTemporalMetrics(
        elapsed_seconds=sum(item.elapsed_seconds for item in items),
        word_count=sum(item.word_count for item in items),
        state_transition_count=sum(item.state_transition_count for item in items),
        learning_event_count=sum(item.learning_event_count for item in items),
    )
