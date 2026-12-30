"""Music of Third Order Ω: a typed multimodal score and Neogenesis bridge.

This module records symbolic correspondences; it does not analyze audio,
generate sound, control lights, or prove universal comprehension.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
import math
from typing import Mapping

from .neogenesis_runtime import NeogenesisRuntime, EvolutionEvent

CHANNELS = frozenset({"sound", "rhythm", "mathematical", "light", "temporal"})


def _text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{field}_must_be_nonempty_trimmed_text")
    return value


def _utc(value: str) -> str:
    _text(value, "occurred_at_utc")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("occurred_at_utc_must_be_iso8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("occurred_at_utc_must_include_timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class MultimodalCue:
    cue_id: str
    onset_ms: int
    duration_ms: int
    channels: Mapping[str, Mapping[str, str | int | float | bool]]

    def validate(self) -> None:
        _text(self.cue_id, "cue_id")
        if isinstance(self.onset_ms, bool) or not isinstance(self.onset_ms, int) or self.onset_ms < 0:
            raise ValueError("onset_ms_must_be_nonnegative_integer")
        if isinstance(self.duration_ms, bool) or not isinstance(self.duration_ms, int) or self.duration_ms <= 0:
            raise ValueError("duration_ms_must_be_positive_integer")
        if not isinstance(self.channels, Mapping) or len(self.channels) < 2:
            raise ValueError("cue_requires_at_least_two_modal_channels")
        if not set(self.channels).issubset(CHANNELS):
            raise ValueError("unsupported_modal_channel")
        for channel, fields in self.channels.items():
            if not isinstance(fields, Mapping) or not fields:
                raise ValueError(f"{channel}_channel_requires_typed_fields")
            for key, value in fields.items():
                _text(key, "channel_field")
                if isinstance(value, float) and not math.isfinite(value):
                    raise ValueError("channel_values_must_be_finite")
                if not isinstance(value, (str, int, float, bool)):
                    raise ValueError("channel_values_must_be_scalar")
                if isinstance(value, str):
                    _text(value, "channel_value")


@dataclass(frozen=True)
class Correspondence:
    relation_id: str
    from_channel: str
    to_channel: str
    rule: str
    evidence_reference: str

    def validate(self) -> None:
        _text(self.relation_id, "relation_id")
        if (not isinstance(self.from_channel, str) or not isinstance(self.to_channel, str)
                or self.from_channel not in CHANNELS or self.to_channel not in CHANNELS):
            raise ValueError("unsupported_correspondence_channel")
        if self.from_channel == self.to_channel:
            raise ValueError("correspondence_channels_must_differ")
        _text(self.rule, "correspondence_rule")
        _text(self.evidence_reference, "evidence_reference")


@dataclass(frozen=True)
class MusicThirdOrderScore:
    score_id: str
    title: str
    intent: str
    order_level: int
    criteria_version: str
    cues: tuple[MultimodalCue, ...]
    correspondences: tuple[Correspondence, ...]
    meta_observation: Mapping[str, str] | None = None
    declared_author: str | None = None
    source_reference: str | None = None

    def validate(self) -> None:
        for field, value in (
            ("score_id", self.score_id), ("title", self.title),
            ("intent", self.intent), ("criteria_version", self.criteria_version),
        ):
            _text(value, field)
        if isinstance(self.order_level, bool) or not isinstance(self.order_level, int) or self.order_level not in (1, 2, 3):
            raise ValueError("order_level_must_be_1_2_or_3")
        if not isinstance(self.cues, tuple) or not self.cues:
            raise ValueError("score_requires_cues_tuple")
        if not isinstance(self.correspondences, tuple) or not self.correspondences:
            raise ValueError("score_requires_correspondences_tuple")
        cue_ids = set()
        previous_onset = -1
        for cue in self.cues:
            if not isinstance(cue, MultimodalCue):
                raise ValueError("cues_must_contain_MultimodalCue")
            cue.validate()
            if cue.cue_id in cue_ids:
                raise ValueError("duplicate_cue_id")
            if cue.onset_ms < previous_onset:
                raise ValueError("cues_must_be_ordered_by_onset")
            cue_ids.add(cue.cue_id)
            previous_onset = cue.onset_ms
        relation_ids = set()
        for relation in self.correspondences:
            if not isinstance(relation, Correspondence):
                raise ValueError("correspondences_must_contain_Correspondence")
            relation.validate()
            if relation.relation_id in relation_ids:
                raise ValueError("duplicate_correspondence_id")
            relation_ids.add(relation.relation_id)
        if self.order_level == 3:
            required = {"observer", "review_question", "revision_policy"}
            if not isinstance(self.meta_observation, Mapping) or not required.issubset(self.meta_observation):
                raise ValueError("third_order_requires_meta_observation_contract")
            for key in required:
                _text(self.meta_observation[key], f"meta_observation_{key}")
        elif self.meta_observation is not None and not isinstance(self.meta_observation, Mapping):
            raise ValueError("meta_observation_must_be_mapping_or_none")
        for field, value in (("declared_author", self.declared_author),
                             ("source_reference", self.source_reference)):
            if value is not None:
                _text(value, field)

    def to_payload(self) -> dict:
        self.validate()
        return asdict(self)

    def sha256(self) -> str:
        encoded = json.dumps(self.to_payload(), sort_keys=True, ensure_ascii=False,
                             separators=(",", ":"), allow_nan=False)
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def record_music_score_hypothesis(
    runtime: NeogenesisRuntime,
    score: MusicThirdOrderScore,
    *,
    occurred_at_utc: str | None = None,
) -> EvolutionEvent:
    """Record a score as a hypothesis; no playback, actuation or adoption occurs."""
    if not isinstance(runtime, NeogenesisRuntime):
        raise ValueError("runtime_must_be_NeogenesisRuntime")
    if not isinstance(score, MusicThirdOrderScore):
        raise ValueError("score_must_be_MusicThirdOrderScore")
    score.validate()
    timestamp_value = (datetime.now(timezone.utc).isoformat()
                       if occurred_at_utc is None else occurred_at_utc)
    timestamp = _utc(timestamp_value)
    digest = score.sha256()
    event_id = f"music-third-order:{score.score_id}:{digest}"
    payload = {
        "schema": "CEUNIA_MUSIC_THIRD_ORDER_OMEGA_V1",
        "component": "music_third_order_language",
        "score": score.to_payload(),
        "score_sha256": digest,
        "universality_status": "hypothesis_not_established",
        "adoption_status": "not_adopted",
        "authorization_status": "not_granted",
        "execution_status": "not_executed",
    }
    content = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                         separators=(",", ":"), allow_nan=False)
    for existing in runtime.events:
        if existing.event_id == event_id:
            if existing.content != content or existing.kind != "hypothesis":
                raise ValueError("existing_music_score_event_conflicts")
            return existing
    refs = [f"sha256:music-third-order-score:{digest}"]
    if score.source_reference:
        refs.append(score.source_reference)
    return runtime.hypothesize(
        event_id=event_id, occurred_at=timestamp, content=content,
        evidence_refs=tuple(refs),
    )
