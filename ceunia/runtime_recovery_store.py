"""Durable runtime execution journal with conservative crash reconciliation.

This journal never retries provider calls. A crash after dispatch intent is
recorded as an unresolved outcome and requires provider-side reconciliation.
"""
from __future__ import annotations

import json
import math
import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone


class RuntimeRecoveryError(RuntimeError):
    pass


_STATES = {
    "AUTHORIZED",
    "RESERVATION_INTENT",
    "RESERVED",
    "DISPATCH_INTENT",
    "COMPLETED",
    "FAILED_PRE_DISPATCH",
    "OUTCOME_UNKNOWN",
}
_TERMINAL = {"COMPLETED", "FAILED_PRE_DISPATCH", "OUTCOME_UNKNOWN"}
_ALLOWED = {
    "AUTHORIZED": {"RESERVATION_INTENT", "FAILED_PRE_DISPATCH"},
    "RESERVATION_INTENT": {"RESERVED", "FAILED_PRE_DISPATCH", "OUTCOME_UNKNOWN"},
    "RESERVED": {"DISPATCH_INTENT", "FAILED_PRE_DISPATCH", "OUTCOME_UNKNOWN"},
    "DISPATCH_INTENT": {"COMPLETED", "OUTCOME_UNKNOWN"},
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _json(value: dict) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


class SQLiteRuntimeRecoveryStore:
    """Persistent state journal keyed by unique task_id."""

    def __init__(self, path: str | Path, *, timeout_seconds: float = 10.0):
        if not isinstance(path, (str, Path)) or not str(path).strip() or str(path).strip() == ":memory:":
            raise ValueError("persistent_filesystem_path_required")
        if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float)) or not math.isfinite(float(timeout_seconds)) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds_must_be_finite_and_positive")
        db_path = Path(path).expanduser()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.path = str(db_path)
        self.timeout_seconds = float(timeout_seconds)
        with closing(self._connect()) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS runtime_execution_journal (
                    task_id TEXT PRIMARY KEY,
                    task_context_sha256 TEXT NOT NULL,
                    approval_id TEXT NOT NULL,
                    provider_id TEXT NOT NULL,
                    state TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS runtime_execution_transitions (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    from_state TEXT,
                    to_state TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(task_id) REFERENCES runtime_execution_journal(task_id)
                )
            """)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=self.timeout_seconds, isolation_level=None)
        db.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def create_authorized(self, *, task_id: str, task_context_sha256: str,
                          approval_id: str, provider_id: str,
                          metadata: dict | None = None) -> dict:
        fields = (task_id, task_context_sha256, approval_id, provider_id)
        if any(not isinstance(v, str) or not v.strip() for v in fields):
            raise ValueError("runtime_journal_identifiers_required")
        now = _utc_now()
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                """INSERT INTO runtime_execution_journal
                   (task_id,task_context_sha256,approval_id,provider_id,state,metadata_json,created_at,updated_at)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (task_id, task_context_sha256, approval_id, provider_id,
                 "AUTHORIZED", _json(metadata or {}), now, now),
            )
            db.execute(
                """INSERT INTO runtime_execution_transitions
                   (task_id,from_state,to_state,metadata_json,created_at)
                   VALUES (?,NULL,'AUTHORIZED',?,?)""",
                (task_id, _json(metadata or {}), now),
            )
            db.commit()
        except sqlite3.IntegrityError as exc:
            if db.in_transaction:
                db.rollback()
            raise RuntimeRecoveryError("task_already_registered_for_recovery") from exc
        except Exception:
            if db.in_transaction:
                db.rollback()
            raise
        finally:
            db.close()
        return self.get(task_id)

    def transition(self, task_id: str, *, expected_state: str,
                   new_state: str, metadata: dict | None = None) -> dict:
        if expected_state not in _STATES or new_state not in _ALLOWED.get(expected_state, set()):
            raise ValueError("runtime_state_transition_not_allowed")
        now = _utc_now()
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT state,metadata_json FROM runtime_execution_journal WHERE task_id=?",
                (task_id,),
            ).fetchone()
            if row is None:
                raise RuntimeRecoveryError("runtime_task_not_found")
            current, old_json = row
            if current != expected_state:
                raise RuntimeRecoveryError("runtime_state_changed_concurrently")
            merged = json.loads(old_json)
            merged.update(metadata or {})
            db.execute(
                """UPDATE runtime_execution_journal
                   SET state=?,metadata_json=?,updated_at=? WHERE task_id=? AND state=?""",
                (new_state, _json(merged), now, task_id, expected_state),
            )
            if db.total_changes < 1:
                raise RuntimeRecoveryError("runtime_state_changed_concurrently")
            db.execute(
                """INSERT INTO runtime_execution_transitions
                   (task_id,from_state,to_state,metadata_json,created_at)
                   VALUES (?,?,?,?,?)""",
                (task_id, expected_state, new_state, _json(metadata or {}), now),
            )
            db.commit()
        except Exception:
            if db.in_transaction:
                db.rollback()
            raise
        finally:
            db.close()
        return self.get(task_id)

    def get(self, task_id: str) -> dict | None:
        with closing(self._connect()) as db:
            row = db.execute(
                """SELECT task_id,task_context_sha256,approval_id,provider_id,state,
                          metadata_json,created_at,updated_at
                   FROM runtime_execution_journal WHERE task_id=?""",
                (task_id,),
            ).fetchone()
        if row is None:
            return None
        return {
            "task_id": row[0], "task_context_sha256": row[1],
            "approval_id": row[2], "provider_id": row[3], "state": row[4],
            "metadata": json.loads(row[5]), "created_at": row[6], "updated_at": row[7],
        }

    def unresolved(self) -> list[dict]:
        with closing(self._connect()) as db:
            rows = db.execute(
                """SELECT task_id,task_context_sha256,approval_id,provider_id,state,
                          metadata_json,created_at,updated_at
                   FROM runtime_execution_journal
                   WHERE state NOT IN ('COMPLETED','FAILED_PRE_DISPATCH','OUTCOME_UNKNOWN')
                   ORDER BY created_at,task_id"""
            ).fetchall()
        return [{
            "task_id": r[0], "task_context_sha256": r[1], "approval_id": r[2],
            "provider_id": r[3], "state": r[4], "metadata": json.loads(r[5]),
            "created_at": r[6], "updated_at": r[7],
        } for r in rows]

    def reconciliation_required(self) -> list[dict]:
        """Return terminal records whose external outcome still needs an operator/provider lookup.

        OUTCOME_UNKNOWN is terminal for automatic execution, but not resolved
        operationally. Keep it visible in a separate reconciliation queue.
        """
        with closing(self._connect()) as db:
            rows = db.execute(
                """SELECT task_id,task_context_sha256,approval_id,provider_id,state,
                          metadata_json,created_at,updated_at
                   FROM runtime_execution_journal
                   WHERE state='OUTCOME_UNKNOWN'
                   ORDER BY updated_at,task_id"""
            ).fetchall()
        items = []
        for r in rows:
            metadata = json.loads(r[5])
            if metadata.get("automatic_retry") is False or metadata.get("uncertain_external_operation"):
                items.append({
                    "task_id": r[0], "task_context_sha256": r[1],
                    "approval_id": r[2], "provider_id": r[3], "state": r[4],
                    "metadata": metadata, "created_at": r[6], "updated_at": r[7],
                })
        return items

    def mark_interrupted_as_unknown(self, task_id: str) -> dict:
        current = self.get(task_id)
        if current is None:
            raise RuntimeRecoveryError("runtime_task_not_found")
        state = current["state"]
        if state in _TERMINAL:
            return current
        if state == "AUTHORIZED":
            return self.transition(task_id, expected_state=state,
                                   new_state="FAILED_PRE_DISPATCH",
                                   metadata={"recovery":"process_interrupted_before_reservation"})
        return self.transition(task_id, expected_state=state,
                               new_state="OUTCOME_UNKNOWN",
                               metadata={"recovery":"interrupted_requires_reconciliation",
                                         "automatic_retry":False})
