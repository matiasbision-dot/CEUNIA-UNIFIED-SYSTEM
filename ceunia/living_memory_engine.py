"""CEUNIA Living Memory Engine Ω1: persistent episodic and reviewed semantic memory.

Uses Ω12 as the append-only, hash-chained event ledger. Retrieval is local and
deterministic. Candidate learning never becomes approved knowledge automatically.
"""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Mapping
import json
import uuid

from ceunia.omega12_verifiable_memory import VerifiableMemory

MEMORY_TYPES = {"episode", "fact", "procedure", "learning_candidate", "relation"}
STATUSES = {"observed", "candidate", "approved", "deprecated", "quarantined"}

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()

def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_required")
    return value.strip()

class LivingMemoryEngine:
    """Small, dependency-free memory service over a persistent Ω12 ledger.

    The caller is responsible for consent, data minimization, and not submitting
    secrets or sensitive personal data without an explicit lawful policy.
    """

    def __init__(self, ledger: VerifiableMemory):
        if not isinstance(ledger, VerifiableMemory):
            raise ValueError("ledger_must_be_VerifiableMemory")
        self.ledger = ledger

    def _emit(self, event_type: str, record: Mapping[str, Any]) -> dict:
        event_id = "memory:" + str(uuid.uuid4())
        return self.ledger.append(event_id, event_type, dict(record))

    def store(self, *, content: str, memory_type: str = "episode",
              source: str = "unspecified", confidence: float = 0.5,
              tags: tuple[str, ...] | list[str] = (),
              evidence_refs: tuple[str, ...] | list[str] = (),
              status: str | None = None, supersedes: str | None = None,
              context: str = "") -> dict:
        content = _text(content, "content")
        source = _text(source, "source")
        if memory_type not in MEMORY_TYPES:
            raise ValueError("invalid_memory_type")
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= float(confidence) <= 1:
            raise ValueError("confidence_must_be_between_0_and_1")
        if not isinstance(tags, (tuple, list)) or any(not isinstance(x, str) or not x.strip() for x in tags):
            raise ValueError("tags_must_be_nonempty_strings")
        if not isinstance(evidence_refs, (tuple, list)) or any(not isinstance(x, str) or not x.strip() for x in evidence_refs):
            raise ValueError("evidence_refs_must_be_nonempty_strings")
        initial = status or ("candidate" if memory_type == "learning_candidate" else "observed")
        if initial not in {"observed", "candidate", "quarantined"}:
            raise ValueError("new_memory_status_must_be_observed_candidate_or_quarantined")
        if supersedes:
            previous = self.get(supersedes)
            if previous["status"] == "quarantined":
                raise ValueError("cannot_supersede_quarantined_memory")
        memory_id = "mem-" + str(uuid.uuid4())
        record = {
            "schema": "CEUNIA_MEMORY_RECORD_V1", "memory_id": memory_id,
            "memory_type": memory_type, "content": content, "source": source,
            "created_at": _now(), "confidence": float(confidence),
            "status": initial, "tags": sorted(set(x.strip() for x in tags)),
            "evidence_refs": list(dict.fromkeys(evidence_refs)),
            "context": context.strip() if isinstance(context, str) else "",
            "supersedes": supersedes, "payload_hash_scope": "Ω12_EVENT_PAYLOAD"
        }
        event = self._emit("MEMORY_STORED", record)
        return {**record, "event_id": event["event_id"], "event_hash": event["event_hash"]}

    def get(self, memory_id: str) -> dict:
        memory_id = _text(memory_id, "memory_id")
        rows = self.ledger.db.execute(
            "SELECT event_id FROM events WHERE event_type IN ('MEMORY_STORED','MEMORY_STATUS_CHANGED','MEMORY_RELATION_CREATED') ORDER BY seq"
        ).fetchall()
        current = None
        for (event_id,) in rows:
            payload = self.ledger.read(event_id)["payload"]
            if not isinstance(payload, dict):
                continue
            if payload.get("memory_id") == memory_id:
                if payload.get("schema") == "CEUNIA_MEMORY_RECORD_V1":
                    current = {**payload, "event_id": event_id, "event_hash": self.ledger.read(event_id)["event_hash"]}
                elif payload.get("schema") == "CEUNIA_MEMORY_STATUS_V1" and current:
                    current["status"] = payload["to_status"]
                    current["status_event_id"] = event_id
        if current is None:
            raise KeyError(memory_id)
        return current

    def retrieve(self, query: str, *, tags: tuple[str, ...] | list[str] = (),
                 memory_types: tuple[str, ...] | list[str] = (),
                 statuses: tuple[str, ...] | list[str] = ("approved", "observed"),
                 limit: int = 10) -> list[dict]:
        query = _text(query, "query").casefold()
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError("limit_must_be_positive_integer")
        if any(s not in STATUSES for s in statuses):
            raise ValueError("invalid_status_filter")
        if any(t not in MEMORY_TYPES for t in memory_types):
            raise ValueError("invalid_memory_type_filter")
        wanted_tags = {x.casefold() for x in tags}
        rows = self.ledger.db.execute(
            "SELECT event_id FROM events WHERE event_type='MEMORY_STORED' ORDER BY seq DESC"
        ).fetchall()
        matches = []
        for (event_id,) in rows:
            record = self.ledger.read(event_id)["payload"]
            if not isinstance(record, dict):
                continue
            try:
                current = self.get(record["memory_id"])
            except KeyError:
                continue
            if current["status"] not in statuses:
                continue
            if memory_types and current["memory_type"] not in memory_types:
                continue
            if wanted_tags and not wanted_tags.issubset({x.casefold() for x in current["tags"]}):
                continue
            haystack = " ".join([current["content"], current["context"], *current["tags"]]).casefold()
            terms = [term for term in query.split() if term]
            score = sum(1 for term in terms if term in haystack)
            if score:
                current["relevance_score"] = score
                matches.append(current)
        matches.sort(key=lambda x: (x["relevance_score"], x["created_at"]), reverse=True)
        return matches[:limit]

    def relate(self, memory_id: str, related_memory_id: str, relation: str) -> dict:
        left, right = self.get(memory_id), self.get(related_memory_id)
        relation = _text(relation, "relation")
        payload = {"schema": "CEUNIA_MEMORY_RELATION_V1", "memory_id": left["memory_id"],
                   "related_memory_id": right["memory_id"], "relation": relation,
                   "created_at": _now(), "status": "observed"}
        event = self._emit("MEMORY_RELATION_CREATED", payload)
        return {**payload, "event_id": event["event_id"]}

    def evaluate(self, memory_id: str, *, reviewer: str, decision: str,
                 rationale: str, evidence_refs: tuple[str, ...] | list[str] = ()) -> dict:
        record = self.get(memory_id)
        reviewer, rationale = _text(reviewer, "reviewer"), _text(rationale, "rationale")
        if decision not in {"approve", "quarantine", "deprecate"}:
            raise ValueError("decision_must_be_approve_quarantine_or_deprecate")
        if record["status"] not in {"observed", "candidate", "approved"}:
            raise ValueError("memory_not_reviewable_in_current_status")
        target = {"approve": "approved", "quarantine": "quarantined", "deprecate": "deprecated"}[decision]
        payload = {"schema": "CEUNIA_MEMORY_STATUS_V1", "memory_id": memory_id,
                   "from_status": record["status"], "to_status": target,
                   "reviewer": reviewer, "rationale": rationale,
                   "evidence_refs": list(evidence_refs), "created_at": _now()}
        event = self._emit("MEMORY_STATUS_CHANGED", payload)
        return {**payload, "event_id": event["event_id"]}

    def consolidate(self, memory_id: str, *, reviewer: str, rationale: str,
                    evidence_refs: tuple[str, ...] | list[str] = ()) -> dict:
        record = self.get(memory_id)
        if record["status"] != "candidate":
            raise ValueError("only_learning_candidates_can_be_consolidated")
        return self.evaluate(memory_id, reviewer=reviewer, decision="approve",
                             rationale=rationale, evidence_refs=evidence_refs)

    def forget(self, memory_id: str, *, reason: str) -> dict:
        record = self.get(memory_id)
        result = self.ledger.redact(record["event_id"], _text(reason, "reason"))
        self._emit("MEMORY_REDACTED", {"memory_id": memory_id, "reason": reason,
                                      "created_at": _now(),
                                      "note": "Original payload removed; hash metadata retained"})
        return result

    def verify(self) -> dict:
        result = self.ledger.verify()
        return {**result, "memory_engine": "CEUNIA_LIVING_MEMORY_OMEGA1",
                "retrieval": "LOCAL_TOKEN_MATCH", "automatic_learning": False}
