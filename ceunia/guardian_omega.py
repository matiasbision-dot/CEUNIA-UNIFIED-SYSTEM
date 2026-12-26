"""Local-first CEUNIA GUARDIÁN Ω artifact provenance registry MVP."""
from __future__ import annotations

import hashlib
import json
import os
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

try:
    import fcntl
except ImportError:  # pragma: no cover - exercised only on non-POSIX platforms
    fcntl = None

SCHEMA_VERSION = "guardian-omega-artifact-v0.2"
CLASSIFICATIONS = {"S0", "S1", "S2", "S3"}


class GuardianError(ValueError):
    """Unsafe or incomplete registry operation."""


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256_file(path, chunk_size=1024 * 1024):
    """Hash a file incrementally without loading its contents into memory."""
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool) or chunk_size <= 0:
        raise GuardianError("chunk_size must be a positive integer")
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _resolve_inside(root, candidate):
    root = Path(root).expanduser().resolve(strict=True)
    raw = Path(candidate).expanduser()
    full = raw.resolve(strict=True) if raw.is_absolute() else (root / raw).resolve(strict=True)
    try:
        relative = full.relative_to(root)
    except ValueError as exc:
        raise GuardianError("artifact must be inside the authorized root") from exc
    if not full.is_file():
        raise GuardianError("artifact must be a regular file")
    return full, relative.as_posix()


def build_artifact_record(*, root, path, artifact_id, source, classification="S1",
                          declared_created_at=None, parent_artifact_id=None, consent=False):
    """Build metadata only. It does not retain or transmit document contents."""
    if not isinstance(artifact_id, str) or not artifact_id.strip():
        raise GuardianError("artifact_id is required")
    if not isinstance(source, str) or not source.strip():
        raise GuardianError("source is required")
    if not isinstance(classification, str) or classification not in CLASSIFICATIONS:
        raise GuardianError("classification must be S0, S1, S2 or S3")
    if not isinstance(consent, bool):
        raise GuardianError("consent must be boolean")
    full, relative = _resolve_inside(root, path)
    flags = []
    if not consent:
        flags.append("CONSENT_NOT_RECORDED")
    if not declared_created_at:
        flags.append("DECLARED_CREATION_TIME_MISSING")
    if not parent_artifact_id:
        flags.append("PARENT_RELATION_UNSPECIFIED")
    return {
        "schema": SCHEMA_VERSION,
        "artifact_id": artifact_id,
        "relative_path": relative,
        "source": source,
        "classification": classification,
        "consent_recorded": consent,
        "declared_created_at": declared_created_at,
        "observed_registered_at": datetime.now(timezone.utc).isoformat(),
        "size_bytes": full.stat().st_size,
        "sha256": sha256_file(full),
        "parent_artifact_id": parent_artifact_id,
        "provenance_flags": flags,
        "authorship_conclusion": "NOT_ASSESSED",
    }


def verify_artifact_record(*, root, record):
    """Check whether the current authorized file still matches its registered metadata."""
    if not isinstance(record, dict):
        raise GuardianError("record must be a mapping")
    relative_path = record.get("relative_path")
    if not isinstance(relative_path, str) or not relative_path:
        raise GuardianError("record relative_path is required")
    try:
        full, relative = _resolve_inside(root, relative_path)
        actual_size = full.stat().st_size
        actual_hash = sha256_file(full)
    except (OSError, ValueError) as exc:
        return {"valid": False, "error": "ARTIFACT_UNAVAILABLE_OR_UNSAFE"}
    if relative != relative_path:
        return {"valid": False, "error": "ARTIFACT_PATH_MISMATCH"}
    if actual_size != record.get("size_bytes"):
        return {"valid": False, "error": "ARTIFACT_SIZE_MISMATCH",
                "actual_size_bytes": actual_size}
    if actual_hash != record.get("sha256"):
        return {"valid": False, "error": "ARTIFACT_HASH_MISMATCH",
                "actual_sha256": actual_hash}
    return {"valid": True, "error": None, "actual_size_bytes": actual_size,
            "actual_sha256": actual_hash}


@contextmanager
def _ledger_lock(lock_path):
    """Cross-process exclusive lock for POSIX ledger writers."""
    if fcntl is None:
        raise GuardianError("cross-process ledger locking is unavailable on this platform")
    lock_path = Path(lock_path)
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+", encoding="utf-8") as lock_stream:
        fcntl.flock(lock_stream.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_stream.fileno(), fcntl.LOCK_UN)


def verify_ledger(ledger_path):
    """Verify event hashes, links, JSONL structure and artifact-ID uniqueness."""
    target = Path(ledger_path)
    if not target.exists():
        return {"valid": True, "events": 0, "error": None}
    expected_previous = None
    seen_ids = set()
    count = 0
    try:
        lines = target.read_text(encoding="utf-8").splitlines()
    except OSError:
        return {"valid": False, "events": 0, "error": "ledger unreadable"}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
            if not isinstance(event, dict):
                raise TypeError("event must be an object")
            claimed_hash = event.pop("event_hash")
            if (not isinstance(claimed_hash, str) or len(claimed_hash) != 64
                    or any(char not in "0123456789abcdef" for char in claimed_hash)):
                raise ValueError("event_hash must be lowercase SHA-256 hex")
            record = event.get("record")
            if not isinstance(record, dict):
                raise TypeError("record must be an object")
            artifact_id = record.get("artifact_id")
            if not isinstance(artifact_id, str) or not artifact_id:
                raise ValueError("artifact_id missing")
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            return {"valid": False, "events": count, "error": f"invalid event at line {number}"}
        if artifact_id in seen_ids:
            return {"valid": False, "events": count, "error": f"duplicate artifact_id at line {number}"}
        if event.get("previous_event_hash") != expected_previous:
            return {"valid": False, "events": count, "error": f"broken chain at line {number}"}
        actual_hash = hashlib.sha256(_canonical(event)).hexdigest()
        if actual_hash != claimed_hash:
            return {"valid": False, "events": count, "error": f"hash mismatch at line {number}"}
        seen_ids.add(artifact_id)
        expected_previous = claimed_hash
        count += 1
    return {"valid": True, "events": count, "error": None}


def append_ledger_event(ledger_path, record):
    """Append a unique metadata event under an exclusive cross-process lock."""
    if not isinstance(record, dict):
        raise GuardianError("record must be a mapping")
    artifact_id = record.get("artifact_id")
    if not isinstance(artifact_id, str) or not artifact_id.strip():
        raise GuardianError("record artifact_id is required")
    target = Path(ledger_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with _ledger_lock(target.with_name(target.name + ".lock")):
        verification = verify_ledger(target)
        if not verification["valid"]:
            raise GuardianError(f"ledger invalid; refusing append: {verification['error']}")
        previous_hash = None
        if target.exists():
            lines = [line for line in target.read_text(encoding="utf-8").splitlines() if line.strip()]
            if lines:
                previous_hash = json.loads(lines[-1])["event_hash"]
                for line in lines:
                    existing = json.loads(line)
                    if existing["record"].get("artifact_id") == artifact_id:
                        raise GuardianError("artifact_id already registered")
        event = {
            "event_type": "ARTIFACT_REGISTERED",
            "record": record,
            "previous_event_hash": previous_hash,
        }
        event["event_hash"] = hashlib.sha256(_canonical(event)).hexdigest()
        with target.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        return event
