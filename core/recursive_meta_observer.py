"""CEUNIA recursive meta-observation (bounded, explicit and auditable).

This module records successive observation layers. It does not infer feelings,
subjective experience, consciousness, or autonomous authority. Every reflective
layer must be supplied explicitly by the caller.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from typing import Any, Callable
from uuid import uuid4


def _canonical_json(value: dict[str, Any]) -> str:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    )


def _digest(value: dict[str, Any]) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class RecursiveObservation:
    event_id: str
    depth: int
    order: str
    subject: str
    observed_state: str
    observer_method: str
    observer_assumptions: tuple[str, ...]
    meta_observation: str | None
    self_model: str | None
    parent_hash: str | None
    created_at: str
    content_hash: str

    def payload(self) -> dict[str, Any]:
        """Return the canonical hash payload, excluding content_hash itself."""
        data = asdict(self)
        data.pop("content_hash")
        return data

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class RecursiveMetaObserver:
    """Bounded chain of first-, second- and third-order observations.

    Depth 1 observes a state.
    Depth 2 explicitly reviews how the first observation was made.
    Depth 3 explicitly reviews the observer's operational self-model.
    The default ceiling is three layers to prevent unbounded self-reference.
    """

    def __init__(
        self,
        *,
        max_depth: int = 3,
        memory: Any | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 1:
            raise ValueError("max_depth_must_be_positive_integer")
        self.max_depth = max_depth
        self.memory = memory
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self._events: list[RecursiveObservation] = []

    def observe(
        self,
        *,
        subject: str,
        observed_state: str,
        observer_method: str,
        observer_assumptions: tuple[str, ...] = (),
        meta_observation: str | None = None,
        self_model: str | None = None,
        parent: RecursiveObservation | None = None,
    ) -> RecursiveObservation:
        for name, value in (
            ("subject", subject),
            ("observed_state", observed_state),
            ("observer_method", observer_method),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_required")
        if not isinstance(observer_assumptions, tuple) or any(
            not isinstance(item, str) or not item.strip()
            for item in observer_assumptions
        ):
            raise ValueError("observer_assumptions_must_be_nonempty_strings")
        if parent is not None and not isinstance(parent, RecursiveObservation):
            raise ValueError("invalid_parent_observation")

        depth = 1 if parent is None else parent.depth + 1
        if depth > self.max_depth:
            raise ValueError("maximum_observation_depth_reached")
        if depth > 1 and (not isinstance(meta_observation, str) or not meta_observation.strip()):
            raise ValueError("meta_observation_required_after_first_order")
        if depth >= 3 and (not isinstance(self_model, str) or not self_model.strip()):
            raise ValueError("operational_self_model_required_at_third_order")
        if parent is not None and not self._valid_single(parent):
            raise ValueError("parent_observation_hash_invalid")
        if parent is not None and parent not in self._events:
            raise ValueError("parent_observation_not_in_this_observer_history")

        timestamp = self.clock()
        if not isinstance(timestamp, datetime) or timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise ValueError("timezone_aware_timestamp_required")

        payload = {
            "event_id": str(uuid4()),
            "depth": depth,
            "order": ("first_order", "second_order", "third_order")[depth - 1]
                if depth <= 3 else f"bounded_order_{depth}",
            "subject": subject.strip(),
            "observed_state": observed_state.strip(),
            "observer_method": observer_method.strip(),
            "observer_assumptions": observer_assumptions,
            "meta_observation": meta_observation.strip() if isinstance(meta_observation, str) else None,
            "self_model": self_model.strip() if isinstance(self_model, str) else None,
            "parent_hash": parent.content_hash if parent else None,
            "created_at": timestamp.astimezone(timezone.utc).isoformat(),
        }
        event = RecursiveObservation(**payload, content_hash=_digest(payload))
        self._events.append(event)
        if self.memory is not None:
            self.memory.store({
                "record_type": "recursive_meta_observation",
                **event.to_dict(),
            })
        return event

    @staticmethod
    def _valid_single(event: RecursiveObservation) -> bool:
        return event.content_hash == _digest(event.payload())

    def history(self) -> tuple[RecursiveObservation, ...]:
        return tuple(self._events)

    def verify_chain(self) -> bool:
        """Verify payload hashes, parent links, depth order and event uniqueness."""
        seen_ids: set[str] = set()
        previous: RecursiveObservation | None = None
        for event in self._events:
            if event.event_id in seen_ids or not self._valid_single(event):
                return False
            seen_ids.add(event.event_id)
            expected_depth = 1 if previous is None else previous.depth + 1
            expected_parent = None if previous is None else previous.content_hash
            if event.depth != expected_depth or event.parent_hash != expected_parent:
                return False
            previous = event
        return True
