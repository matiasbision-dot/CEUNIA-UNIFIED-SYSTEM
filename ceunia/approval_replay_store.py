"""Persistent, atomic one-time consumption for verified CEUNIA approvals.

This module prevents replay across process restarts and concurrent workers.
It does NOT authenticate an approver or verify a digital signature. Callers
must verify the approval cryptographically and authorize its scope first.
"""
from __future__ import annotations

import math
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path


class ApprovalReplayError(PermissionError):
    """Approval or task was already consumed, or its claim is invalid."""


def _aware_utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _required(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_required")
    return value.strip()


class SQLiteApprovalReplayStore:
    """Durable one-time approval ledger backed by SQLite.

    Use a filesystem path on durable storage. Each consume call opens its own
    connection and takes an IMMEDIATE write transaction so concurrent workers
    cannot both consume the same approval or task.
    """

    def __init__(self, path: str | Path, *, timeout_seconds: float = 10.0):
        if not isinstance(path, (str, Path)) or not str(path).strip():
            raise ValueError("persistent_filesystem_path_required")
        if str(path).strip() == ":memory:":
            raise ValueError("persistent_filesystem_path_required")
        if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float)) or not math.isfinite(float(timeout_seconds)) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds_must_be_finite_and_positive")
        db_path = Path(path).expanduser()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.path = str(db_path)
        self.timeout_seconds = float(timeout_seconds)
        with closing(self._connect()) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS consumed_approvals (
                    approval_id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL UNIQUE,
                    principal TEXT NOT NULL,
                    provider_id TEXT NOT NULL,
                    scope TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    consumed_at TEXT NOT NULL
                )
            """)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=self.timeout_seconds, isolation_level=None)
        db.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def consume(
        self,
        *,
        approval_id: str,
        task_id: str,
        principal: str,
        provider_id: str,
        scope: str,
        expires_at: datetime,
        now: datetime | None = None,
    ) -> dict:
        approval_id = _required(approval_id, "approval_id")
        task_id = _required(task_id, "task_id")
        principal = _required(principal, "principal")
        provider_id = _required(provider_id, "provider_id")
        scope = _required(scope, "scope")
        expiry = _aware_utc(expires_at, "expires_at")
        consumed = _aware_utc(now if now is not None else datetime.now(timezone.utc), "now")
        if consumed >= expiry:
            raise ApprovalReplayError("approval_expired")

        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            # Recheck at the serialization point so a claim that expires while
            # waiting for the write lock cannot be consumed after its deadline.
            consumed = _aware_utc(now if now is not None else datetime.now(timezone.utc), "now")
            if consumed >= expiry:
                raise ApprovalReplayError("approval_expired")
            try:
                db.execute(
                    """INSERT INTO consumed_approvals
                    (approval_id, task_id, principal, provider_id, scope, expires_at, consumed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (approval_id, task_id, principal, provider_id, scope,
                     expiry.isoformat(), consumed.isoformat()),
                )
            except sqlite3.IntegrityError as exc:
                db.rollback()
                raise ApprovalReplayError("approval_or_task_already_consumed") from exc
            db.commit()
        except Exception:
            if db.in_transaction:
                db.rollback()
            raise
        finally:
            db.close()

        return {
            "approval_id": approval_id,
            "task_id": task_id,
            "principal": principal,
            "provider_id": provider_id,
            "scope": scope,
            "expires_at": expiry.isoformat(),
            "consumed_at": consumed.isoformat(),
            "status": "CONSUMED_ONCE",
        }

    def get_receipt_for_task(self, task_id: str) -> dict | None:
        """Return the durable consumption receipt for timeout reconciliation."""
        task_id = _required(task_id, "task_id")
        with closing(self._connect()) as db:
            row = db.execute(
                """SELECT approval_id, task_id, principal, provider_id, scope,
                          expires_at, consumed_at
                   FROM consumed_approvals WHERE task_id = ?""",
                (task_id,),
            ).fetchone()
        if row is None:
            return None
        return dict(zip(
            ("approval_id", "task_id", "principal", "provider_id", "scope",
             "expires_at", "consumed_at"), row
        ))

    def is_consumed(self, approval_id: str) -> bool:
        approval_id = _required(approval_id, "approval_id")
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT 1 FROM consumed_approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
        return row is not None
