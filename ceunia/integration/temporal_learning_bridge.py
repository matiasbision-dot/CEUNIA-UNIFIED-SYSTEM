"""Conservative bridge from offline edge events into Learning Continuum.

The bridge never promotes evidence, executes actions, or rewrites source timestamps.
It imports one verified source event at a time into the existing NEOGENESIS
hash chain, retaining the complete offline event envelope as an observation.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import hashlib
import json
from datetime import datetime

from ..neogenesis_runtime import EvidenceLevel, EventKind, NeogenesisRuntime
from .temporal_offline_continuum import OfflineContinuum, OfflineEvent


class ImportDisposition(str, Enum):
    IMPORTED = "IMPORTED"
    ALREADY_IMPORTED = "ALREADY_IMPORTED"
    BLOCKED_INVALID_SOURCE_CHAIN = "BLOCKED_INVALID_SOURCE_CHAIN"
    BLOCKED_INVALID_TARGET_CHAIN = "BLOCKED_INVALID_TARGET_CHAIN"
    BLOCKED_OUT_OF_ORDER_TIME = "BLOCKED_OUT_OF_ORDER_TIME"


@dataclass(frozen=True)
class ImportResult:
    source_event_id: str
    target_event_id: str | None
    disposition: ImportDisposition
    reason: str


class TemporalLearningBridge:
    """Explicit adapter; Learning Continuum remains the evidence authority."""

    @staticmethod
    def _target_id(event: OfflineEvent) -> str:
        identity = f"{event.device_id}\0{event.event_id}".encode("utf-8")
        return "offline-" + hashlib.sha256(identity).hexdigest()

    def import_event(
        self, *, source: OfflineContinuum, event: OfflineEvent,
        target: NeogenesisRuntime,
    ) -> ImportResult:
        if not source.verify_chain() or event not in source.events:
            return ImportResult(
                event.event_id, None, ImportDisposition.BLOCKED_INVALID_SOURCE_CHAIN,
                "source_chain_invalid_or_event_not_in_source_journal",
            )

        target_id = self._target_id(event)
        if not target.verify_chain():
            return ImportResult(
                event.event_id, target_id, ImportDisposition.BLOCKED_INVALID_TARGET_CHAIN,
                "target_learning_chain_invalid",
            )
        if any(item.event_id == target_id for item in target.events):
            return ImportResult(
                event.event_id, target_id, ImportDisposition.ALREADY_IMPORTED,
                "target_event_id_already_present",
            )

        if target.events:
            last = target.events[-1].occurred_at
            if event.occurred_at < datetime.fromisoformat(
                last.replace("Z", "+00:00")
            ):
                return ImportResult(
                    event.event_id, target_id, ImportDisposition.BLOCKED_OUT_OF_ORDER_TIME,
                    "source_timestamp_precedes_learning_continuum_head_no_timestamp_rewrite",
                )

        envelope = {
            "source_system": "CEUNIA_OFFLINE_CONTINUUM",
            "source_event_id": event.event_id,
            "source_device_id": event.device_id,
            "source_sequence": event.sequence,
            "source_logical_tick": event.logical_tick,
            "source_entity_id": event.entity_id,
            "source_base_version": event.base_version,
            "source_event_type": event.event_type,
            "source_occurred_at": event.occurred_at.isoformat(),
            "source_previous_hash": event.previous_hash,
            "source_event_hash": event.event_hash,
            "payload": dict(event.payload),
            "evidence_promotion": "NOT_AUTHORIZED_BY_BRIDGE",
            "action_execution": "NOT_PERFORMED",
        }
        target.record(
            event_id=target_id,
            occurred_at=event.occurred_at.isoformat(),
            kind=EventKind.OBSERVATION,
            content=json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False),
            evidence_level=EvidenceLevel.UNKNOWN,
            evidence_refs=(f"offline-event:{event.device_id}:{event.event_id}",
                           f"offline-sha256:{event.event_hash}"),
        )
        return ImportResult(
            event.event_id, target_id, ImportDisposition.IMPORTED,
            "source_event_preserved_as_unknown_observation",
        )
