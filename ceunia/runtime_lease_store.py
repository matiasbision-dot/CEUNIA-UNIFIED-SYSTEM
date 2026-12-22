"""SQLite-backed process leases with monotonically increasing fencing tokens.

This is a single-host coordination primitive. A downstream resource must
validate the fencing token on every protected write/dispatch; merely passing
a token through an adapter does not fence a stale worker. SQLite on a shared
network filesystem is not a distributed-lock guarantee.
"""
from __future__ import annotations

import math
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path


class RuntimeLeaseError(RuntimeError):
    """Lease is held, expired, or no longer owned by the caller."""


def _instant(value: datetime | None) -> datetime:
    value = value or datetime.now(timezone.utc)
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("lease_time_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


def _required(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_required")
    return value.strip()


class SQLiteRuntimeLeaseStore:
    """Atomic per-task lease store with durable, monotonic fencing counters."""

    def __init__(self, path: str | Path, *, timeout_seconds: float = 10.0):
        if not isinstance(path, (str, Path)) or not str(path).strip() or str(path).strip() == ":memory:":
            raise ValueError("persistent_filesystem_path_required")
        if (isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float))
                or not math.isfinite(float(timeout_seconds)) or timeout_seconds <= 0):
            raise ValueError("timeout_seconds_must_be_finite_and_positive")
        db_path = Path(path).expanduser()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.path = str(db_path)
        self.timeout_seconds = float(timeout_seconds)
        with closing(self._connect()) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS runtime_lease_counters (
                task_id TEXT PRIMARY KEY, last_token INTEGER NOT NULL CHECK(last_token > 0)
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS runtime_leases (
                task_id TEXT PRIMARY KEY, owner_id TEXT NOT NULL,
                fencing_token INTEGER NOT NULL, expires_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )""")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=self.timeout_seconds, isolation_level=None)
        db.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        return db

    def acquire(self, task_id: str, owner_id: str, *, lease_seconds: float,
                now: datetime | None = None) -> dict:
        task_id = _required(task_id, "task_id")
        owner_id = _required(owner_id, "owner_id")
        if (isinstance(lease_seconds, bool) or not isinstance(lease_seconds, (int, float))
                or not math.isfinite(float(lease_seconds)) or lease_seconds <= 0):
            raise ValueError("lease_seconds_must_be_finite_and_positive")
        instant = _instant(now)
        expires = instant + timedelta(seconds=float(lease_seconds))
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT owner_id, fencing_token, expires_at FROM runtime_leases WHERE task_id=?",
                (task_id,),
            ).fetchone()
            if row is not None and datetime.fromisoformat(row[2]) > instant:
                raise RuntimeLeaseError("task_lease_already_held")
            counter = db.execute(
                "SELECT last_token FROM runtime_lease_counters WHERE task_id=?", (task_id,)
            ).fetchone()
            token = (counter[0] if counter else 0) + 1
            db.execute(
                """INSERT INTO runtime_lease_counters(task_id,last_token) VALUES(?,?)
                   ON CONFLICT(task_id) DO UPDATE SET last_token=excluded.last_token""",
                (task_id, token),
            )
            db.execute(
                """INSERT INTO runtime_leases(task_id,owner_id,fencing_token,expires_at,updated_at)
                   VALUES(?,?,?,?,?)
                   ON CONFLICT(task_id) DO UPDATE SET owner_id=excluded.owner_id,
                   fencing_token=excluded.fencing_token,expires_at=excluded.expires_at,
                   updated_at=excluded.updated_at""",
                (task_id, owner_id, token, expires.isoformat(), instant.isoformat()),
            )
            db.commit()
        except Exception:
            if db.in_transaction:
                db.rollback()
            raise
        finally:
            db.close()
        return {"task_id": task_id, "owner_id": owner_id,
                "fencing_token": token, "expires_at": expires.isoformat()}

    def assert_current(self, task_id: str, owner_id: str, fencing_token: int,
                       *, now: datetime | None = None) -> dict:
        task_id = _required(task_id, "task_id")
        owner_id = _required(owner_id, "owner_id")
        if isinstance(fencing_token, bool) or not isinstance(fencing_token, int) or fencing_token < 1:
            raise ValueError("fencing_token_must_be_positive_integer")
        instant = _instant(now)
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT owner_id,fencing_token,expires_at FROM runtime_leases WHERE task_id=?",
                (task_id,),
            ).fetchone()
        if (row is None or row[0] != owner_id or row[1] != fencing_token
                or datetime.fromisoformat(row[2]) <= instant):
            raise RuntimeLeaseError("lease_not_current")
        return {"task_id": task_id, "owner_id": owner_id,
                "fencing_token": fencing_token, "expires_at": row[2]}

    def renew(self, task_id: str, owner_id: str, fencing_token: int, *,
              lease_seconds: float, now: datetime | None = None) -> dict:
        task_id = _required(task_id, "task_id")
        owner_id = _required(owner_id, "owner_id")
        if (isinstance(lease_seconds, bool) or not isinstance(lease_seconds, (int, float))
                or not math.isfinite(float(lease_seconds)) or lease_seconds <= 0):
            raise ValueError("lease_seconds_must_be_finite_and_positive")
        instant = _instant(now)
        expires = instant + timedelta(seconds=float(lease_seconds))
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            cursor = db.execute(
                """UPDATE runtime_leases SET expires_at=?,updated_at=?
                   WHERE task_id=? AND owner_id=? AND fencing_token=? AND expires_at>?""",
                (expires.isoformat(), instant.isoformat(), task_id, owner_id,
                 fencing_token, instant.isoformat()),
            )
            if cursor.rowcount != 1:
                raise RuntimeLeaseError("lease_not_current")
            db.commit()
        except Exception:
            if db.in_transaction:
                db.rollback()
            raise
        finally:
            db.close()
        return {"task_id": task_id, "owner_id": owner_id,
                "fencing_token": fencing_token, "expires_at": expires.isoformat()}

    def release(self, task_id: str, owner_id: str, fencing_token: int) -> bool:
        task_id = _required(task_id, "task_id")
        owner_id = _required(owner_id, "owner_id")
        with closing(self._connect()) as db:
            cursor = db.execute(
                "DELETE FROM runtime_leases WHERE task_id=? AND owner_id=? AND fencing_token=?",
                (task_id, owner_id, fencing_token),
            )
        return cursor.rowcount == 1
