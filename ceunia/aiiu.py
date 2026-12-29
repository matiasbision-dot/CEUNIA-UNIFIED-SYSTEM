"""CEUNIA AIIU: bounded, provenance-preserving interoperable learning.

This module integrates declared learning records. It does not infer truth,
train provider models, grant permissions, or execute actions.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import hashlib
import json
from typing import Iterable

from .neogenesis_runtime import EvidenceLevel, NeogenesisRuntime


SCHEMA_VERSION = "CEUNIA-AIIU-1.0"


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def _sha256(value: object) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _timestamp(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("occurred_at_required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("occurred_at_must_be_iso8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("occurred_at_must_include_timezone")
    return parsed.isoformat().replace("+00:00", "Z")


class LearningStatus(str, Enum):
    OBSERVED = "observed"
    INTERPRETED = "interpreted"
    HYPOTHESIS = "hypothesis"
    CANDIDATE = "candidate"
    APPROVED = "approved"
    ADOPTED = "adopted"
    REJECTED = "rejected"
    INCONCLUSIVE = "inconclusive"


@dataclass(frozen=True)
class LearningContribution:
    learning_id: str
    producer_id: str
    producer_scope: str
    influence_scope: str
    claim: str
    status: LearningStatus | str
    evidence_level: EvidenceLevel | str
    occurred_at: str
    evidence_refs: tuple[str, ...] = ()
    related_learning_ids: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()

    def normalized(self) -> dict:
        required = ("learning_id", "producer_id", "producer_scope",
                    "influence_scope", "claim")
        for field in required:
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field}_required")
        status = self.status.value if isinstance(self.status, LearningStatus) else str(self.status)
        evidence = (self.evidence_level.value if isinstance(self.evidence_level, EvidenceLevel)
                    else str(self.evidence_level))
        if status not in {item.value for item in LearningStatus}:
            raise ValueError("unsupported_learning_status")
        if evidence not in {item.value for item in EvidenceLevel}:
            raise ValueError("unsupported_evidence_level")
        for field in ("evidence_refs", "related_learning_ids", "limitations"):
            value = getattr(self, field)
            if isinstance(value, (str, bytes)) or not isinstance(value, Iterable):
                raise ValueError(f"{field}_must_be_iterable_of_strings")
            if any(not isinstance(item, str) or not item.strip() for item in value):
                raise ValueError(f"{field}_must_contain_nonempty_strings")
        refs = tuple(dict.fromkeys(self.evidence_refs))
        related = tuple(dict.fromkeys(self.related_learning_ids))
        if self.learning_id in related:
            raise ValueError("learning_cannot_reference_itself")
        return {
            "schema": SCHEMA_VERSION,
            "learning_id": self.learning_id.strip(),
            "producer_id": self.producer_id.strip(),
            "producer_scope": self.producer_scope.strip(),
            "influence_scope": self.influence_scope.strip(),
            "claim": self.claim.strip(),
            "status": status,
            "evidence_level": evidence,
            "occurred_at": _timestamp(self.occurred_at),
            "evidence_refs": list(refs),
            "related_learning_ids": list(related),
            "limitations": list(dict.fromkeys(self.limitations)),
            # Interoperability never inherits or expands execution authority.
            "authorization": "not_granted",
            "execution": "not_executed",
        }


@dataclass(frozen=True)
class IntegrationResult:
    integration_id: str
    learning_ids: tuple[str, ...]
    producer_ids: tuple[str, ...]
    relationship_count: int
    evidence_level: str
    requires_human_review: bool
    authorization: str
    execution: str
    digest: str


class AIIURegistry:
    """In-memory AIIU registry with optional append-only runtime recording."""

    def __init__(self, runtime: NeogenesisRuntime | None = None) -> None:
        self.runtime = runtime if runtime is not None else NeogenesisRuntime()
        self._contributions: dict[str, dict] = {}
        self._digests: dict[str, str] = {}
        self._integrations: dict[str, IntegrationResult] = {}

    @property
    def contributions(self) -> tuple[dict, ...]:
        return tuple(self._contributions[key].copy() for key in sorted(self._contributions))

    @property
    def integrations(self) -> tuple[IntegrationResult, ...]:
        return tuple(self._integrations[key] for key in sorted(self._integrations))

    def register(self, contribution: LearningContribution) -> str:
        if not isinstance(contribution, LearningContribution):
            raise TypeError("contribution_must_be_LearningContribution")
        record = contribution.normalized()
        digest = _sha256(record)
        learning_id = record["learning_id"]
        existing = self._digests.get(learning_id)
        if existing is not None:
            if existing != digest:
                raise ValueError("learning_id_collision_different_content")
            return digest
        missing = [item for item in record["related_learning_ids"]
                   if item not in self._contributions]
        if missing:
            raise ValueError("related_learning_ids_not_registered")
        self._contributions[learning_id] = record
        self._digests[learning_id] = digest
        return digest

    def integrate(self, learning_ids: Iterable[str], *, occurred_at: str) -> IntegrationResult:
        if isinstance(learning_ids, (str, bytes)) or not isinstance(learning_ids, Iterable):
            raise ValueError("learning_ids_must_be_iterable")
        raw_ids = tuple(learning_ids)
        if any(not isinstance(item, str) or not item.strip() for item in raw_ids):
            raise ValueError("learning_ids_must_contain_nonempty_strings")
        ids = tuple(sorted(set(raw_ids)))
        if len(ids) < 2:
            raise ValueError("integration_requires_at_least_two_contributions")
        if any(item not in self._contributions for item in ids):
            raise ValueError("unknown_learning_id")
        timestamp = _timestamp(occurred_at)
        records = [self._contributions[item] for item in ids]
        producers = tuple(sorted({item["producer_id"] for item in records}))
        if len(producers) < 2:
            raise ValueError("integration_requires_distinct_producers")
        linked_pairs = set()
        selected = set(ids)
        for record in records:
            for related in record["related_learning_ids"]:
                if related in selected:
                    linked_pairs.add(tuple(sorted((record["learning_id"], related))))
        # Shared scope is not assumed: cross-scope integration requires human review.
        scopes = {item["influence_scope"] for item in records}
        cross_scope = len(scopes) > 1
        evidence_levels = {item["evidence_level"] for item in records}
        aggregate_evidence = (
            EvidenceLevel.VERIFIED.value
            if evidence_levels == {EvidenceLevel.VERIFIED.value}
            else EvidenceLevel.NEGATIVE.value
            if EvidenceLevel.NEGATIVE.value in evidence_levels
            else EvidenceLevel.PROVISIONAL.value
            if EvidenceLevel.PROVISIONAL.value in evidence_levels
            else EvidenceLevel.UNKNOWN.value
        )
        payload = {
            "schema": SCHEMA_VERSION,
            "learning_ids": list(ids),
            "producer_ids": list(producers),
            "contribution_digests": {item: self._digests[item] for item in ids},
            "relationship_edges": [list(pair) for pair in sorted(linked_pairs)],
            "influence_scopes": sorted(scopes),
            "cross_scope": cross_scope,
            "requires_human_review": cross_scope,
            "aggregate_evidence_level": aggregate_evidence,
            "metaorchestrator_learning": (
                "integrated_relationship_snapshot_not_ground_truth"
            ),
            "authorization": "not_granted",
            "execution": "not_executed",
            "occurred_at": timestamp,
        }
        # Identity is content-addressed to selected contributions and declared
        # relationships, not replay time. Replays remain idempotent.
        identity_payload = {key: value for key, value in payload.items()
                            if key != "occurred_at"}
        digest = _sha256(identity_payload)
        integration_id = f"aiiu-{digest[:24]}"
        result = IntegrationResult(
            integration_id=integration_id,
            learning_ids=ids,
            producer_ids=producers,
            relationship_count=len(linked_pairs),
            evidence_level=aggregate_evidence,
            requires_human_review=cross_scope,
            authorization="not_granted",
            execution="not_executed",
            digest=digest,
        )
        existing = self._integrations.get(integration_id)
        if existing is not None:
            return existing
        # Record only after all validation succeeds. Runtime append is fail-closed.
        self.runtime.evaluate(
            event_id=integration_id,
            occurred_at=timestamp,
            content=_canonical(payload),
            evidence_level=aggregate_evidence,
            evidence_refs=tuple(
                ref for record in records for ref in record["evidence_refs"]
            ),
        )
        self._integrations[integration_id] = result
        return result

    def verify(self) -> bool:
        if not self.runtime.verify_chain():
            return False
        if not all(self._digests[key] == _sha256(value)
                   for key, value in self._contributions.items()):
            return False
        events = {event.event_id: event for event in self.runtime.events}
        for integration_id, result in self._integrations.items():
            event = events.get(integration_id)
            if event is None or event.kind != "evaluation":
                return False
            try:
                payload = json.loads(event.content)
            except (TypeError, ValueError):
                return False
            identity_payload = {key: value for key, value in payload.items()
                                if key != "occurred_at"}
            if (_sha256(identity_payload) != result.digest
                    or payload.get("authorization") != "not_granted"
                    or payload.get("execution") != "not_executed"):
                return False
        return True
