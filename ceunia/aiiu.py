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

from .metacode.evolution import canonical_json, sha256_json
from .neogenesis_persistence import NeogenesisLedgerAdapter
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
        normalized_iterables = {}
        for field in ("evidence_refs", "related_learning_ids", "limitations"):
            value = getattr(self, field)
            if isinstance(value, (str, bytes)) or not isinstance(value, Iterable):
                raise ValueError(f"{field}_must_be_iterable_of_strings")
            # Materialize once: generators must not be consumed by validation
            # before they are normalized into the persisted provenance record.
            items = tuple(value)
            if any(not isinstance(item, str) or not item.strip() for item in items):
                raise ValueError(f"{field}_must_contain_nonempty_strings")
            normalized_iterables[field] = tuple(dict.fromkeys(item.strip() for item in items))
        refs = normalized_iterables["evidence_refs"]
        related = normalized_iterables["related_learning_ids"]
        limitations = normalized_iterables["limitations"]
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
            "limitations": list(limitations),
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

    def __init__(self, runtime: NeogenesisRuntime | None = None, *,
                 memory_engine=None) -> None:
        self.runtime = runtime if runtime is not None else NeogenesisRuntime()
        self.persistence = None
        if memory_engine is not None:
            self.persistence = NeogenesisLedgerAdapter(memory_engine)
            self.persistence.restore_runtime(self.runtime)
        self._contributions: dict[str, dict] = {}
        self._digests: dict[str, str] = {}
        self._integrations: dict[str, IntegrationResult] = {}
        self._restore_registry_from_runtime()

    def _restore_registry_from_runtime(self) -> None:
        for event in self.runtime.events:
            try:
                payload = json.loads(event.content)
            except (TypeError, ValueError):
                continue
            if event.kind == "observation" and payload.get("event_type") == "AIIU_CONTRIBUTION":
                record = payload.get("contribution")
                if not isinstance(record, dict):
                    raise RuntimeError("invalid_persisted_aiiu_contribution")
                learning_id = record.get("learning_id")
                if not isinstance(learning_id, str) or learning_id in self._contributions:
                    raise RuntimeError("duplicate_or_invalid_persisted_aiiu_learning_id")
                digest = _sha256(record)
                if digest != payload.get("contribution_sha256"):
                    raise RuntimeError("persisted_aiiu_contribution_digest_mismatch")
                self._contributions[learning_id] = record
                self._digests[learning_id] = digest
            elif event.kind == "evaluation" and payload.get("event_type") == "AIIU_INTEGRATION":
                identity = payload.get("identity_payload")
                if not isinstance(identity, dict):
                    raise RuntimeError("invalid_persisted_aiiu_integration")
                digest = _sha256(identity)
                integration_id = f"aiiu-{digest[:24]}"
                ids = tuple(identity.get("learning_ids", ()))
                producers = tuple(identity.get("producer_ids", ()))
                self._integrations[integration_id] = IntegrationResult(
                    integration_id=integration_id,
                    learning_ids=ids,
                    producer_ids=producers,
                    relationship_count=len(identity.get("relationship_edges", ())),
                    evidence_level=identity.get("aggregate_evidence_level", "unknown"),
                    requires_human_review=bool(identity.get("requires_human_review")),
                    authorization=identity.get("authorization", "not_granted"),
                    execution=identity.get("execution", "not_executed"),
                    digest=digest,
                )

    @property
    def contributions(self) -> tuple[dict, ...]:
        # Deep copies prevent callers mutating nested provenance lists in-place.
        return tuple(json.loads(_canonical(self._contributions[key]))
                     for key in sorted(self._contributions))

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
        event_id = f"aiiu-contribution-{digest[:24]}"
        self.runtime.observe(
            event_id=event_id,
            occurred_at=record["occurred_at"],
            content=_canonical({
                "event_type": "AIIU_CONTRIBUTION",
                "contribution": record,
                "contribution_sha256": digest,
            }),
            evidence_level=record["evidence_level"],
            evidence_refs=tuple(record["evidence_refs"]),
        )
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
            "event_type": "AIIU_INTEGRATION",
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
            content=_canonical({
                "event_type": "AIIU_INTEGRATION",
                "identity_payload": identity_payload,
                "integration_payload": payload,
            }),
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
        for learning_id, record in self._contributions.items():
            digest = self._digests[learning_id]
            event = events.get(f"aiiu-contribution-{digest[:24]}")
            if event is None or event.kind != "observation":
                return False
            try:
                envelope = json.loads(event.content)
            except (TypeError, ValueError):
                return False
            if (envelope.get("event_type") != "AIIU_CONTRIBUTION"
                    or envelope.get("contribution") != record
                    or envelope.get("contribution_sha256") != digest):
                return False
        for integration_id, result in self._integrations.items():
            if (not set(result.learning_ids).issubset(self._contributions)
                    or len(result.producer_ids) < 2
                    or any(self._contributions[item]["producer_id"] not in result.producer_ids
                           for item in result.learning_ids)):
                return False
            event = events.get(integration_id)
            if event is None or event.kind != "evaluation":
                return False
            try:
                envelope = json.loads(event.content)
            except (TypeError, ValueError):
                return False
            if envelope.get("event_type") != "AIIU_INTEGRATION":
                return False
            identity_payload = envelope.get("identity_payload")
            payload = envelope.get("integration_payload")
            if not isinstance(identity_payload, dict) or not isinstance(payload, dict):
                return False

            # Recompute the expected integration from registered source records.
            # A matching digest beside a divergent payload is not sufficient.
            expected_identity = {
                key: value for key, value in payload.items()
                if key != "occurred_at"
            }
            expected_digests = {
                item: self._digests[item] for item in result.learning_ids
                if item in self._digests
            }
            if len(expected_digests) != len(result.learning_ids):
                return False
            expected_producers = tuple(sorted({
                self._contributions[item]["producer_id"]
                for item in result.learning_ids
            }))
            expected_edges = set()
            selected = set(result.learning_ids)
            for item in result.learning_ids:
                for related in self._contributions[item]["related_learning_ids"]:
                    if related in selected:
                        expected_edges.add(tuple(sorted((item, related))))
            scopes = {
                self._contributions[item]["influence_scope"]
                for item in result.learning_ids
            }
            evidence_levels = {
                self._contributions[item]["evidence_level"]
                for item in result.learning_ids
            }
            expected_evidence = (
                EvidenceLevel.VERIFIED.value
                if evidence_levels == {EvidenceLevel.VERIFIED.value}
                else EvidenceLevel.NEGATIVE.value
                if EvidenceLevel.NEGATIVE.value in evidence_levels
                else EvidenceLevel.PROVISIONAL.value
                if EvidenceLevel.PROVISIONAL.value in evidence_levels
                else EvidenceLevel.UNKNOWN.value
            )
            identity_fields = (
                "schema", "event_type", "learning_ids", "producer_ids",
                "contribution_digests", "relationship_edges", "influence_scopes",
                "cross_scope", "requires_human_review", "aggregate_evidence_level",
                "metaorchestrator_learning", "authorization", "execution",
            )
            if (
                identity_payload != expected_identity
                or _sha256(identity_payload) != result.digest
                or integration_id != f"aiiu-{result.digest[:24]}"
                or {key: payload.get(key) for key in identity_fields} != identity_payload
                or tuple(payload.get("learning_ids", ())) != result.learning_ids
                or tuple(payload.get("producer_ids", ())) != expected_producers
                or result.producer_ids != expected_producers
                or payload.get("contribution_digests") != expected_digests
                or {tuple(edge) for edge in payload.get("relationship_edges", ())} != expected_edges
                or result.relationship_count != len(expected_edges)
                or payload.get("influence_scopes") != sorted(scopes)
                or payload.get("cross_scope") != (len(scopes) > 1)
                or payload.get("requires_human_review") != (len(scopes) > 1)
                or result.requires_human_review != (len(scopes) > 1)
                or payload.get("aggregate_evidence_level") != expected_evidence
                or result.evidence_level != expected_evidence
                or result.authorization != "not_granted"
                or result.execution != "not_executed"
                or payload.get("authorization") != "not_granted"
                or payload.get("execution") != "not_executed"
                or event.evidence_level != expected_evidence
            ):
                return False
            try:
                occurred_at = _timestamp(payload.get("occurred_at"))
            except (TypeError, ValueError):
                return False
            if occurred_at != event.occurred_at:
                return False
        return True

    def build_cer_bundle(self, *, code_version: str, environment: str) -> dict:
        """Build a MetaCode-compatible, content-addressed AIIU evidence bundle."""
        if not isinstance(code_version, str) or not code_version.strip():
            raise ValueError("code_version_required")
        if not isinstance(environment, str) or not environment.strip():
            raise ValueError("environment_required")
        if not self.verify():
            raise RuntimeError("aiiu_registry_integrity_verification_failed")
        content = {
            "schema": "CEUNIA-CER-AIIU-1.0",
            "code_version": code_version,
            "environment": environment,
            "contributions": [
                {"record": self._contributions[key], "sha256": self._digests[key]}
                for key in sorted(self._contributions)
            ],
            "integrations": [
                {
                    "integration_id": item.integration_id,
                    "learning_ids": list(item.learning_ids),
                    "producer_ids": list(item.producer_ids),
                    "relationship_count": item.relationship_count,
                    "evidence_level": item.evidence_level,
                    "requires_human_review": item.requires_human_review,
                    "authorization": item.authorization,
                    "execution": item.execution,
                    "digest": item.digest,
                }
                for item in self.integrations
            ],
            "runtime_head_sha256": self.runtime.head_hash,
            "governance": {
                "source_truth_independently_validated": False,
                "interoperability_grants_authority": False,
                "actions_executed": False,
            },
        }
        return {
            **content,
            "bundle_sha256": sha256_json(content),
        }
