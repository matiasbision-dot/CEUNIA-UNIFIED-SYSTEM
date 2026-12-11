"""Local-first CEUNIA GUARDIÁN Ω artifact provenance registry MVP."""
from __future__ import annotations
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "guardian-omega-artifact-v0.1"
CLASSIFICATIONS = {"S0", "S1", "S2", "S3"}

class GuardianError(ValueError):
    """Unsafe or incomplete registry operation."""

def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def sha256_file(path, chunk_size=1024 * 1024):
    """Hash a file incrementally without loading its contents into memory."""
    if chunk_size <= 0:
        raise GuardianError("chunk_size must be positive")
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
    if classification not in CLASSIFICATIONS:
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

def append_ledger_event(ledger_path, record):
    """Append a hash-chained metadata event; raw artifact contents are excluded."""
    target = Path(ledger_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    previous_hash = None
    if target.exists():
        lines = [line for line in target.read_text(encoding="utf-8").splitlines() if line.strip()]
        if lines:
            try:
                previous_hash = json.loads(lines[-1])["event_hash"]
            except (json.JSONDecodeError, KeyError, TypeError) as exc:
                raise GuardianError("ledger tail invalid; refusing append") from exc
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

def verify_ledger(ledger_path):
    """Verify event hashes and links in a JSONL ledger."""
    target = Path(ledger_path)
    if not target.exists():
        return {"valid": True, "events": 0, "error": None}
    expected_previous = None
    count = 0
    for number, line in enumerate(target.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
            claimed_hash = event.pop("event_hash")
        except (json.JSONDecodeError, KeyError, TypeError):
            return {"valid": False, "events": count, "error": f"invalid event at line {number}"}
        if event.get("previous_event_hash") != expected_previous:
            return {"valid": False, "events": count, "error": f"broken chain at line {number}"}
        actual_hash = hashlib.sha256(_canonical(event)).hexdigest()
        if actual_hash != claimed_hash:
            return {"valid": False, "events": count, "error": f"hash mismatch at line {number}"}
        expected_previous = claimed_hash
        count += 1
    return {"valid": True, "events": count, "error": None}
