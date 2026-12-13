"""Append-only SQLite evidence memory for ONECLICK mobility decisions.

Stores observations and Punto Albedrío decisions. No provider calls, booking,
driver requests, payment, or execution authorization are implemented here.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
import json
import sqlite3
from pathlib import Path

from .mobility_autonomy import PADecision


class MobilityMemory:
    def __init__(self, database_path: str | Path):
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        db = sqlite3.connect(self.database_path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def _initialize(self):
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS mobility_cases (
                    case_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS mobility_events (
                    event_id TEXT PRIMARY KEY,
                    case_id TEXT NOT NULL REFERENCES mobility_cases(case_id),
                    event_type TEXT NOT NULL,
                    source TEXT NOT NULL,
                    observed_at TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL UNIQUE,
                    payload_json TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_mobility_events_case
                    ON mobility_events(case_id, observed_at, event_id);
                CREATE TABLE IF NOT EXISTS pa_decisions (
                    decision_id TEXT PRIMARY KEY,
                    case_id TEXT NOT NULL REFERENCES mobility_cases(case_id),
                    action TEXT NOT NULL,
                    rationale TEXT NOT NULL,
                    decided_at TEXT NOT NULL,
                    decision_json TEXT NOT NULL
                );
            """)

    def create_case(self, case_id: str, *, created_at: datetime) -> bool:
        if not isinstance(case_id, str) or not case_id.strip():
            raise ValueError("case_id_required")
        if not isinstance(created_at, datetime) or created_at.tzinfo is None or created_at.utcoffset() is None:
            raise ValueError("created_at_must_be_timezone_aware")
        with self._connect() as db:
            existing = db.execute(
                "SELECT created_at FROM mobility_cases WHERE case_id=?", (case_id,)
            ).fetchone()
            if existing:
                if existing["created_at"] != created_at.isoformat():
                    raise ValueError("case_id_creation_conflict")
                return False
            db.execute("INSERT INTO mobility_cases VALUES (?, ?)", (case_id, created_at.isoformat()))
            return True

    def append_event(self, *, case_id: str, event_type: str, source: str,
                     observed_at: datetime, idempotency_key: str,
                     payload: dict) -> bool:
        for name, value in (("case_id", case_id), ("event_type", event_type),
                            ("source", source), ("idempotency_key", idempotency_key)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_required")
        if not isinstance(observed_at, datetime) or observed_at.tzinfo is None or observed_at.utcoffset() is None:
            raise ValueError("observed_at_must_be_timezone_aware")
        if not isinstance(payload, dict):
            raise ValueError("event_payload_must_be_object")
        payload_json = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
        digest_input = json.dumps({
            "case_id": case_id, "event_type": event_type, "source": source,
            "observed_at": observed_at.isoformat(), "payload": payload,
        }, sort_keys=True, separators=(",", ":"), default=str)
        event_id = hashlib.sha256(digest_input.encode("utf-8")).hexdigest()
        with self._connect() as db:
            if not db.execute("SELECT 1 FROM mobility_cases WHERE case_id=?", (case_id,)).fetchone():
                raise ValueError("mobility_case_must_exist")
            existing = db.execute(
                "SELECT event_id FROM mobility_events WHERE idempotency_key=?",
                (idempotency_key,),
            ).fetchone()
            if existing:
                if existing["event_id"] == event_id:
                    return False
                raise ValueError("event_idempotency_conflict")
            db.execute(
                "INSERT INTO mobility_events VALUES (?, ?, ?, ?, ?, ?, ?)",
                (event_id, case_id, event_type, source, observed_at.isoformat(),
                 idempotency_key, payload_json),
            )
            return True

    def save_pa_decision(self, case_id: str, decision: PADecision) -> bool:
        if not isinstance(decision, PADecision):
            raise ValueError("pa_decision_required")
        if decision.execution_authorized or decision.booking_authorized or decision.payment_authorized:
            raise ValueError("pa_decision_must_not_authorize_execution")
        with self._connect() as db:
            if not db.execute("SELECT 1 FROM mobility_cases WHERE case_id=?", (case_id,)).fetchone():
                raise ValueError("mobility_case_must_exist")
            snapshot = {
                "decision_id": decision.decision_id,
                "action": decision.action.value,
                "rationale": decision.rationale,
                "evidence_ids": list(decision.evidence_ids),
                "decided_at": decision.decided_at.isoformat(),
                "execution_authorized": False,
                "booking_authorized": False,
                "payment_authorized": False,
            }
            serialized = json.dumps(snapshot, sort_keys=True, separators=(",", ":"))
            existing = db.execute(
                "SELECT decision_json FROM pa_decisions WHERE decision_id=?",
                (decision.decision_id,),
            ).fetchone()
            if existing:
                if existing["decision_json"] != serialized:
                    raise ValueError("decision_id_snapshot_conflict")
                return False
            db.execute(
                "INSERT INTO pa_decisions VALUES (?, ?, ?, ?, ?, ?)",
                (decision.decision_id, case_id, decision.action.value,
                 decision.rationale, decision.decided_at.isoformat(), serialized),
            )
            return True

    def get_history(self, case_id: str) -> dict:
        with self._connect() as db:
            case = db.execute(
                "SELECT case_id, created_at FROM mobility_cases WHERE case_id=?", (case_id,)
            ).fetchone()
            if not case:
                raise ValueError("mobility_case_not_found")
            events = db.execute(
                "SELECT event_id, event_type, source, observed_at, payload_json "
                "FROM mobility_events WHERE case_id=? ORDER BY observed_at, event_id",
                (case_id,),
            ).fetchall()
            decisions = db.execute(
                "SELECT decision_id, action, rationale, decided_at, decision_json "
                "FROM pa_decisions WHERE case_id=? ORDER BY decided_at, decision_id",
                (case_id,),
            ).fetchall()
            return {
                "case": {"case_id": case["case_id"], "created_at": case["created_at"]},
                "events": [{
                    "event_id": row["event_id"], "event_type": row["event_type"],
                    "source": row["source"], "observed_at": row["observed_at"],
                    "payload": json.loads(row["payload_json"]),
                } for row in events],
                "decisions": [json.loads(row["decision_json"]) for row in decisions],
            }
