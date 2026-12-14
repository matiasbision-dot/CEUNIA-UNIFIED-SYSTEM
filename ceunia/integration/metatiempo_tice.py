"""CEUNIA MetaTiempo Ω / TICE v1.

Deterministic sequence relations and typed temporal observations.
This module records mathematical structure; it does not claim that the
sequences predict astronomical, biological, cognitive, or physical events.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable


BINARY_DOUBLING = (1, 2, 4, 8, 16, 32, 64)
TESLA_FIBONACCI = (3, 6, 9, 15, 24, 39, 63)
SUPERPERIOD_COUNT = 7


@dataclass(frozen=True)
class TICECoordinate:
    """One paired index across the binary and additive research sequences."""

    superperiod: int
    binary_value: int
    additive_value: int

    @property
    def difference(self) -> int:
        return self.binary_value - self.additive_value


def tice_coordinates() -> tuple[TICECoordinate, ...]:
    """Return the seven declared sequence pairs without interpolation."""
    return tuple(
        TICECoordinate(i, binary, additive)
        for i, (binary, additive) in enumerate(
            zip(BINARY_DOUBLING, TESLA_FIBONACCI), start=1
        )
    )


def validate_sequences() -> bool:
    """Validate doubling and the 3,6-seeded Fibonacci-type recurrence."""
    if len(BINARY_DOUBLING) != SUPERPERIOD_COUNT:
        return False
    if len(TESLA_FIBONACCI) != SUPERPERIOD_COUNT:
        return False
    if BINARY_DOUBLING[0] != 1 or any(
        right != left * 2
        for left, right in zip(BINARY_DOUBLING, BINARY_DOUBLING[1:])
    ):
        return False
    if TESLA_FIBONACCI[:2] != (3, 6):
        return False
    return all(
        TESLA_FIBONACCI[i] == TESLA_FIBONACCI[i - 1] + TESLA_FIBONACCI[i - 2]
        for i in range(2, SUPERPERIOD_COUNT)
    )


@dataclass(frozen=True)
class EquinoxAnchor:
    """A sourced astronomical equinox timestamp with stated uncertainty.

    The source should identify an ephemeris or authoritative astronomical
    publication. No portal, dimensional transition, or global equal-daylight
    claim is inferred from this record.
    """

    event_id: str
    event: str
    occurred_at: datetime
    source: str
    uncertainty_seconds: float

    def validate(self) -> None:
        if not self.event_id.strip() or not self.source.strip():
            raise ValueError("event_id_and_source_required")
        if self.event not in {"march_equinox", "september_equinox"}:
            raise ValueError("unsupported_equinox_event")
        if (
            not isinstance(self.occurred_at, datetime)
            or self.occurred_at.tzinfo is None
            or self.occurred_at.utcoffset() is None
        ):
            raise ValueError("equinox_timestamp_must_be_timezone_aware")
        if self.uncertainty_seconds < 0:
            raise ValueError("uncertainty_cannot_be_negative")

    @property
    def occurred_at_utc(self) -> datetime:
        self.validate()
        return self.occurred_at.astimezone(timezone.utc)


@dataclass(frozen=True)
class InteractionTemporalMetrics:
    """Observable communication metrics, not hidden model-compute telemetry."""

    elapsed_seconds: float
    word_count: int
    state_transition_count: int
    learning_event_count: int

    def validate(self) -> None:
        if self.elapsed_seconds <= 0:
            raise ValueError("elapsed_seconds_must_be_positive")
        if min(
            self.word_count,
            self.state_transition_count,
            self.learning_event_count,
        ) < 0:
            raise ValueError("counts_cannot_be_negative")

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
        if self.word_count == 0:
            return 0.0
        return self.state_transition_count * 100.0 / self.word_count


def validate_anchor_set(anchors: Iterable[EquinoxAnchor]) -> tuple[EquinoxAnchor, ...]:
    """Validate and preserve sourced anchors in chronological order."""
    validated = tuple(anchors)
    for anchor in validated:
        anchor.validate()
    return tuple(sorted(validated, key=lambda item: item.occurred_at_utc))
