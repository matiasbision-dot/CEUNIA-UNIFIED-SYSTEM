"""Durable Neogenesis Ω³ event adapter over the existing Living Memory ledger.

No second database is created. Runtime events and reviewed candidates share the
VerifiableMemory ledger already used by LivingMemoryEngine and EvolutionRuntime.
"""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
import json
from typing import Iterable, Mapping

from .living_memory_engine import LivingMemoryEngine
from .neogenesis_runtime import NeogenesisRuntime

RUNTIME_EVENT_SCHEMA = "CEUNIA_NEOGENESIS_RUNTIME_EVENT_V1"
CANDIDATE_SCHEMA = "CEUNIA_NEOGENESIS_CANDIDATE_V1"
CATALOG_SCHEMA = "CEUNIA_NEOGENESIS_REFERENCE_CATALOG_V1"


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


class NeogenesisLedgerAdapter:
    """Persist and restore one NeogenesisRuntime on the shared Ω12 ledger."""

    def __init__(self, memory_engine: LivingMemoryEngine):
        if not isinstance(memory_engine, LivingMemoryEngine):
            raise ValueError("memory_engine_must_be_LivingMemoryEngine")
        self.memory_engine = memory_engine
        self.ledger = memory_engine.ledger

    def persist_event(self, event, sequence: int) -> None:
        if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 0:
            raise ValueError("sequence_must_be_nonnegative_integer")
        event_data = asdict(event)
        payload = {
            "schema": RUNTIME_EVENT_SCHEMA,
            "sequence": sequence,
            "event": event_data,
        }
        ledger_event_id = f"neogenesis-runtime:{event.event_id}"
        try:
            existing = self.ledger.read(ledger_event_id)
        except KeyError:
            self.ledger.append(ledger_event_id, "NEOGENESIS_RUNTIME_EVENT", payload)
            return
        if existing.get("payload") is None:
            raise RuntimeError("neogenesis_runtime_event_payload_redacted")
        if _canonical(existing["payload"]) != _canonical(payload):
            raise RuntimeError("neogenesis_runtime_event_conflict")

    def load_events(self) -> tuple[dict, ...]:
        rows = self.ledger.db.execute(
            "SELECT event_id FROM events WHERE event_type='NEOGENESIS_RUNTIME_EVENT' ORDER BY seq"
        ).fetchall()
        records = []
        for (ledger_event_id,) in rows:
            stored = self.ledger.read(ledger_event_id)
            payload = stored.get("payload")
            if not isinstance(payload, Mapping) or payload.get("schema") != RUNTIME_EVENT_SCHEMA:
                raise RuntimeError("invalid_neogenesis_runtime_event_record")
            if not isinstance(payload.get("event"), Mapping):
                raise RuntimeError("neogenesis_runtime_event_body_required")
            sequence = payload.get("sequence")
            if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 0:
                raise RuntimeError("invalid_neogenesis_runtime_sequence")
            records.append(dict(payload))
        records.sort(key=lambda item: item["sequence"])
        sequences = [item["sequence"] for item in records]
        if sequences != list(range(len(records))):
            raise RuntimeError("neogenesis_runtime_sequence_gap_or_duplicate")
        return tuple(records)

    def restore_runtime(self, runtime: NeogenesisRuntime) -> NeogenesisRuntime:
        if not isinstance(runtime, NeogenesisRuntime):
            raise ValueError("runtime_must_be_NeogenesisRuntime")
        verification = self.verify()
        if verification.get("valid") is not True:
            raise RuntimeError("living_memory_ledger_integrity_failed")
        records = self.load_events()
        if runtime.events:
            if len(runtime.events) != len(records):
                if records:
                    raise RuntimeError("neogenesis_runtime_memory_ledger_length_mismatch")
                runtime.attach_event_sink(self.persist_event, replay_existing=True)
                return runtime
            for current, stored in zip(runtime.events, records):
                if _canonical(asdict(current)) != _canonical(stored["event"]):
                    raise RuntimeError("neogenesis_runtime_memory_ledger_mismatch")
        else:
            for stored in records:
                item = stored["event"]
                restored = runtime.record(
                    event_id=item["event_id"],
                    occurred_at=item["occurred_at"],
                    kind=item["kind"],
                    content=item["content"],
                    evidence_level=item["evidence_level"],
                    evidence_refs=item["evidence_refs"],
                )
                if _canonical(asdict(restored)) != _canonical(item):
                    raise RuntimeError("neogenesis_runtime_event_hash_mismatch")
        runtime.attach_event_sink(self.persist_event)
        return runtime

    def store_candidate(
        self,
        *,
        pattern_key: str,
        assessment: Mapping,
        base_event_id: str,
        evidence_refs: Iterable[str],
    ) -> dict:
        if not isinstance(pattern_key, str) or not pattern_key.strip():
            raise ValueError("pattern_key_required")
        if not isinstance(assessment, Mapping):
            raise ValueError("assessment_must_be_mapping")
        if not isinstance(base_event_id, str) or not base_event_id.strip():
            raise ValueError("base_event_id_required")
        refs = tuple(evidence_refs)
        if any(not isinstance(ref, str) or not ref.strip() for ref in refs):
            raise ValueError("evidence_refs_must_be_nonempty_strings")
        for existing in self.list_candidates(
            statuses=("candidate", "approved", "quarantined", "deprecated"),
            limit=10000,
        ):
            try:
                existing_payload = json.loads(existing["content"])
            except (TypeError, json.JSONDecodeError):
                continue
            if existing_payload.get("base_event_id") == base_event_id:
                return existing
        payload = {
            "schema": CANDIDATE_SCHEMA,
            "pattern_key": pattern_key,
            "assessment": dict(assessment),
            "base_event_id": base_event_id,
            "promotion_authorized": False,
            "execution_status": "not_executed",
        }
        return self.memory_engine.store(
            content=_canonical(payload),
            memory_type="learning_candidate",
            source="CEUNIA_NEOGENESIS_ENGINE_OMEGA3",
            confidence=0.5,
            tags=("neogenesis_omega3", "candidate", "relational"),
            evidence_refs=refs,
            status="candidate",
            context="Unpromoted relational neogenesis candidate; review required.",
        )

    def review_candidate(
        self,
        memory_id: str,
        *,
        reviewer: str,
        decision: str,
        rationale: str,
        evidence_refs: Iterable[str] = (),
    ) -> dict:
        record = self.memory_engine.get(memory_id)
        try:
            payload = json.loads(record["content"])
        except (TypeError, json.JSONDecodeError) as exc:
            raise ValueError("candidate_payload_unavailable_or_invalid") from exc
        if not isinstance(payload, dict) or payload.get("schema") != CANDIDATE_SCHEMA:
            raise ValueError("memory_record_is_not_a_neogenesis_candidate")
        return self.memory_engine.evaluate(
            memory_id,
            reviewer=reviewer,
            decision=decision,
            rationale=rationale,
            evidence_refs=tuple(evidence_refs),
        )

    def list_candidates(self, *, statuses=("candidate", "approved", "quarantined", "deprecated"),
                        limit: int = 1000) -> list[dict]:
        return self.memory_engine.retrieve(
            CANDIDATE_SCHEMA,
            tags=("neogenesis_omega3", "candidate"),
            memory_types=("learning_candidate",),
            statuses=tuple(statuses),
            limit=limit,
        )

    def list_catalogs(self, *, statuses=("observed", "approved"),
                      limit: int = 1000) -> list[dict]:
        return self.memory_engine.retrieve(
            "reference_catalog",
            tags=("neogenesis_omega3", "reference_catalog"),
            memory_types=("fact",),
            statuses=tuple(statuses),
            limit=limit,
        )

    def load_reference_patterns(self) -> frozenset[str]:
        catalogs = []
        for record in self.list_catalogs(statuses=("approved",), limit=10000):
            try:
                payload = json.loads(record["content"])
            except (TypeError, json.JSONDecodeError) as exc:
                raise RuntimeError("invalid_neogenesis_reference_catalog_payload") from exc
            if not isinstance(payload, dict) or payload.get("schema") != CATALOG_SCHEMA:
                raise RuntimeError("invalid_neogenesis_reference_catalog_schema")
            version = payload.get("version")
            previous = payload.get("previous_version")
            patterns = payload.get("pattern_keys")
            adopted = payload.get("adopted_pattern_key")
            if (isinstance(version, bool) or not isinstance(version, int) or version < 1
                    or isinstance(previous, bool) or not isinstance(previous, int)
                    or previous != version - 1):
                raise RuntimeError("invalid_neogenesis_reference_catalog_version_chain")
            if (not isinstance(patterns, list) or not patterns
                    or any(not isinstance(item, str) or not item.strip() for item in patterns)
                    or len(set(patterns)) != len(patterns)
                    or patterns != sorted(patterns)
                    or adopted not in patterns):
                raise RuntimeError("invalid_neogenesis_reference_catalog_patterns")
            if (not isinstance(payload.get("candidate_memory_id"), str)
                    or not payload["candidate_memory_id"].strip()
                    or not isinstance(payload.get("rationale"), str)
                    or not payload["rationale"].strip()
                    or payload.get("promotion_authorized") is not True
                    or payload.get("execution_status") != "not_executed"):
                raise RuntimeError("invalid_neogenesis_reference_catalog_governance")
            try:
                occurred_at = datetime.fromisoformat(
                    payload["occurred_at"].replace("Z", "+00:00")
                )
            except (KeyError, AttributeError, TypeError, ValueError) as exc:
                raise RuntimeError("invalid_neogenesis_reference_catalog_timestamp") from exc
            if occurred_at.tzinfo is None or occurred_at.utcoffset() is None:
                raise RuntimeError("invalid_neogenesis_reference_catalog_timestamp")
            catalogs.append((version, payload))
        if not catalogs:
            return frozenset()
        catalogs.sort(key=lambda item: item[0])
        versions = [version for version, _ in catalogs]
        if versions != list(range(1, len(versions) + 1)):
            raise RuntimeError("neogenesis_reference_catalog_version_gap_or_duplicate")
        return frozenset(catalogs[-1][1]["pattern_keys"])

    def adopt_candidate(
        self,
        memory_id: str,
        *,
        reviewer: str,
        rationale: str,
        occurred_at: str,
        evidence_refs: Iterable[str] = (),
        baseline_patterns: Iterable[str] = (),
    ) -> dict:
        if not isinstance(occurred_at, str) or not occurred_at.strip() or occurred_at != occurred_at.strip():
            raise ValueError("occurred_at_required_and_trimmed")
        try:
            stamp = datetime.fromisoformat(occurred_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("occurred_at_must_be_iso8601") from exc
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError("occurred_at_must_include_timezone")
        if not isinstance(reviewer, str) or not reviewer.strip():
            raise ValueError("reviewer_required")
        if not isinstance(rationale, str) or not rationale.strip():
            raise ValueError("rationale_required")
        extra_refs = tuple(evidence_refs)
        baseline = tuple(baseline_patterns)
        if any(not isinstance(item, str) or not item.strip() for item in baseline):
            raise ValueError("baseline_patterns_must_be_nonempty_strings")
        if any(not isinstance(ref, str) or not ref.strip() for ref in extra_refs):
            raise ValueError("evidence_refs_must_be_nonempty_strings")
        candidate = self.memory_engine.get(memory_id)
        if candidate.get("status") != "approved":
            raise ValueError("candidate_must_be_approved_before_adoption")
        try:
            candidate_payload = json.loads(candidate["content"])
        except (TypeError, json.JSONDecodeError) as exc:
            raise ValueError("candidate_payload_unavailable_or_invalid") from exc
        if not isinstance(candidate_payload, dict) or candidate_payload.get("schema") != CANDIDATE_SCHEMA:
            raise ValueError("memory_record_is_not_a_neogenesis_candidate")
        pattern_key = candidate_payload.get("pattern_key")
        if not isinstance(pattern_key, str) or not pattern_key:
            raise ValueError("candidate_pattern_key_required")

        catalogs = []
        for record in self.list_catalogs(statuses=("observed", "approved"), limit=10000):
            try:
                payload = json.loads(record["content"])
            except (TypeError, json.JSONDecodeError):
                continue
            if payload.get("schema") == CATALOG_SCHEMA and isinstance(payload.get("version"), int):
                catalogs.append((payload["version"], record, payload))
        approved = [(v, r, p) for v, r, p in catalogs if r.get("status") == "approved"]
        latest_approved = max(approved, key=lambda item: item[0]) if approved else None
        approved_patterns = set(latest_approved[2].get("pattern_keys", ())) if latest_approved else set()
        current_patterns = approved_patterns | set(baseline)
        prior_adoption = min(
            ((v, r, p) for v, r, p in approved
             if p.get("adopted_pattern_key") == pattern_key),
            key=lambda item: item[0],
            default=None,
        )
        if prior_adoption is not None:
            return {
                "catalog_memory_id": prior_adoption[1]["memory_id"],
                "version": prior_adoption[0],
                "pattern_key": pattern_key,
                "pattern_keys": tuple(sorted(prior_adoption[2].get("pattern_keys", current_patterns))),
                "candidate_memory_id": prior_adoption[2].get("candidate_memory_id", memory_id),
                "already_adopted": True,
            }
        if pattern_key in approved_patterns and latest_approved is not None:
            return {
                "catalog_memory_id": latest_approved[1]["memory_id"],
                "version": latest_approved[0],
                "pattern_key": pattern_key,
                "pattern_keys": tuple(sorted(current_patterns)),
                "candidate_memory_id": memory_id,
                "already_adopted": True,
            }

        pending = next(
            ((v, r, p) for v, r, p in catalogs
             if r.get("status") == "observed"
             and p.get("candidate_memory_id") == memory_id
             and p.get("adopted_pattern_key") == pattern_key),
            None,
        )
        unresolved_pending = [
            record for _, record, payload in catalogs
            if record.get("status") == "observed"
            and payload.get("candidate_memory_id") != memory_id
        ]
        if unresolved_pending:
            raise RuntimeError("unresolved_neogenesis_catalog_version")
        if pending:
            version, catalog_record, catalog_payload = pending
        else:
            max_version = max((v for v, _, _ in catalogs), default=0)
            version = max_version + 1
            pattern_keys = sorted(current_patterns | {pattern_key})
            refs = tuple(dict.fromkeys(
                tuple(candidate.get("evidence_refs", ())) + extra_refs
            ))
            catalog_payload = {
                "schema": CATALOG_SCHEMA,
                "version": version,
                "previous_version": latest_approved[0] if latest_approved else 0,
                "pattern_keys": pattern_keys,
                "adopted_pattern_key": pattern_key,
                "candidate_memory_id": memory_id,
                "occurred_at": occurred_at,
                "rationale": rationale,
                "promotion_authorized": True,
                "execution_status": "not_executed",
            }
            catalog_record = self.memory_engine.store(
                content=_canonical(catalog_payload),
                memory_type="fact",
                source="CEUNIA_NEOGENESIS_REFERENCE_CATALOG",
                confidence=1.0,
                tags=("neogenesis_omega3", "reference_catalog", f"version_{version}"),
                evidence_refs=refs,
                status="observed",
                context="Versioned reference catalog; adoption is explicit and review-gated.",
            )
        approved_record = self.memory_engine.evaluate(
            catalog_record["memory_id"],
            reviewer=reviewer,
            decision="approve",
            rationale=rationale,
            evidence_refs=extra_refs,
        )
        return {
            "catalog_memory_id": catalog_record["memory_id"],
            "version": version,
            "pattern_key": pattern_key,
            "pattern_keys": tuple(sorted(current_patterns | {pattern_key})),
            "candidate_memory_id": memory_id,
            "already_adopted": False,
            "record": approved_record,
        }

    def verify(self) -> dict:
        return self.memory_engine.verify()
