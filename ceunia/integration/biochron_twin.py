"""BIOCHRON Ω: offline-first temporal continuity for a CEUNIA digital twin."""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone
from typing import Any, Mapping

SCHEMA = "ceunia.biochron-twin.v1"
EVENT_SCHEMA = "ceunia.biochron-event.v1"
EVIDENCE = {"measured", "estimated", "simulated", "unknown"}

def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def _sha(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()

def _validate_event(event: Mapping[str, Any], *, twin_id: str) -> None:
    if event.get("schema") != EVENT_SCHEMA or event.get("twin_id") != twin_id:
        raise ValueError("invalid_event_schema_or_twin_id")
    if event.get("evidence_type") not in EVIDENCE:
        raise ValueError("invalid_event_evidence_type")
    if not isinstance(event.get("event_id"), str) or not isinstance(event.get("event_sha256"), str):
        raise ValueError("event_hashes_required")
    identity = {k: v for k, v in event.items() if k not in {"event_id", "event_sha256"}}
    if event["event_id"] != _sha(identity):
        raise ValueError("event_id_integrity_check_failed")
    without_event_hash = {k: v for k, v in event.items() if k != "event_sha256"}
    if event["event_sha256"] != _sha(without_event_hash):
        raise ValueError("event_integrity_check_failed")


def _validate_ledger(ledger: Mapping[str, Any]) -> None:
    if ledger.get("schema") != SCHEMA or not isinstance(ledger.get("events"), list):
        raise ValueError("unsupported_or_invalid_ledger")
    expected = _sha({k: v for k, v in ledger.items() if k != "ledger_sha256"})
    if ledger.get("ledger_sha256") != expected:
        raise ValueError("ledger_integrity_check_failed")
    for event in ledger["events"]:
        _validate_event(event, twin_id=ledger.get("twin_id"))



def _utc(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp_required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("timestamp_must_be_iso8601") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp_must_include_timezone")
    return parsed.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")

def _dt(value: str) -> datetime:
    return datetime.fromisoformat(_utc(value).replace("Z", "+00:00"))

def create_twin(twin_id: str, *, created_at_utc: str, actor_id: str) -> dict[str, Any]:
    if not twin_id.strip() or not actor_id.strip():
        raise ValueError("twin_id_and_actor_id_required")
    body = {"schema": SCHEMA, "twin_id": twin_id, "created_at_utc": _utc(created_at_utc),
            "actor_id": actor_id, "events": [],
            "sync": {"last_successful_sync_utc": None, "pending_event_count": 0}}
    body["ledger_sha256"] = _sha(body)
    return body

def make_event(*, twin_id: str, actor_id: str, observed_at_utc: str, event_type: str,
               payload: Mapping[str, Any], evidence_type: str = "measured",
               source: str = "user", sequence: int = 1) -> dict[str, Any]:
    if evidence_type not in EVIDENCE:
        raise ValueError("invalid_evidence_type")
    if not twin_id.strip() or not actor_id.strip() or not event_type.strip():
        raise ValueError("identity_and_event_type_required")
    if sequence < 1:
        raise ValueError("sequence_must_be_positive")
    body = {"schema": EVENT_SCHEMA, "twin_id": twin_id, "actor_id": actor_id,
            "sequence": sequence, "observed_at_utc": _utc(observed_at_utc),
            "event_type": event_type, "evidence_type": evidence_type,
            "source": source, "payload": dict(payload)}
    body["event_id"] = _sha(body)
    body["event_sha256"] = _sha(body)
    return body

def append_event(ledger: Mapping[str, Any], event: Mapping[str, Any]) -> dict[str, Any]:
    _validate_ledger(ledger)
    _validate_event(event, twin_id=ledger.get("twin_id"))
    events = list(ledger.get("events", []))
    existing = next((item for item in events if item.get("event_id") == event.get("event_id")), None)
    if existing is not None:
        if existing.get("event_sha256") != event.get("event_sha256"):
            raise ValueError("event_id_collision")
        return dict(ledger)
    candidate = dict(event)
    events.append(candidate)
    events.sort(key=lambda item: (item["observed_at_utc"], item["actor_id"], item["sequence"], item["event_id"]))
    result = {**dict(ledger), "events": events}
    result["sync"] = {**dict(ledger.get("sync", {})), "pending_event_count": len(events)}
    result["ledger_sha256"] = _sha({k: v for k, v in result.items() if k != "ledger_sha256"})
    return result

def estimate_keratin_growth(*, baseline_at_utc: str, observed_at_utc: str,
        hair_rate_mm_per_month: float = 10.0, fingernail_rate_mm_per_month: float = 3.47,
        baseline_hair_mm: float = 0.0, baseline_nail_mm: float = 0.0) -> dict[str, Any]:
    """Population-prior projection only; output is always labelled simulated."""
    start, end = _dt(baseline_at_utc), _dt(observed_at_utc)
    if end < start:
        raise ValueError("observation_precedes_baseline")
    if hair_rate_mm_per_month < 0 or fingernail_rate_mm_per_month < 0:
        raise ValueError("growth_rates_must_be_nonnegative")
    days = (end - start).total_seconds() / 86400.0
    months = days / 30.4375
    return {"baseline_at_utc": _utc(baseline_at_utc), "projected_at_utc": _utc(observed_at_utc),
        "elapsed_days": round(days, 6),
        "hair_length_delta_mm": round(hair_rate_mm_per_month * months, 4),
        "fingernail_length_delta_mm": round(fingernail_rate_mm_per_month * months, 4),
        "baseline_hair_mm": float(baseline_hair_mm), "baseline_nail_mm": float(baseline_nail_mm),
        "projected_hair_mm": round(float(baseline_hair_mm) + hair_rate_mm_per_month * months, 4),
        "projected_nail_mm": round(float(baseline_nail_mm) + fingernail_rate_mm_per_month * months, 4),
        "evidence_type": "simulated", "calibration": "population_prior_not_individual_measurement",
        "clinical_use": False}

def reconcile_ledgers(local: Mapping[str, Any], remote: Mapping[str, Any], *,
                      synced_at_utc: str) -> dict[str, Any]:
    """Union immutable events, deduplicate, and surface collisions without LWW."""
    _validate_ledger(local)
    _validate_ledger(remote)
    if local.get("twin_id") != remote.get("twin_id"):
        raise ValueError("twin_id_mismatch")
    merged: dict[str, dict[str, Any]] = {}
    conflicts = []
    for event in [*local.get("events", []), *remote.get("events", [])]:
        event_id = event.get("event_id")
        previous = merged.get(event_id)
        if previous is None:
            merged[event_id] = dict(event)
        elif previous.get("event_sha256") != event.get("event_sha256"):
            conflicts.append({"event_id": str(event_id), "type": "event_id_collision"})
    events = sorted(merged.values(), key=lambda item: (
        item["observed_at_utc"], item["actor_id"], item["sequence"], item["event_id"]))
    synced = _utc(synced_at_utc)
    body = {"schema": SCHEMA, "twin_id": local["twin_id"],
        "created_at_utc": min(local["created_at_utc"], remote["created_at_utc"]),
        "actor_id": local.get("actor_id"), "events": events,
        "sync": {"last_successful_sync_utc": synced,
            "pending_event_count": len(conflicts), "conflicts": conflicts,
            "reconciliation": "append_only_union_no_silent_last_write_wins"}}
    body["ledger_sha256"] = _sha(body)
    return body

def latest_snapshot(ledger: Mapping[str, Any]) -> dict[str, Any] | None:
    _validate_ledger(ledger)
    snapshots = [e for e in ledger.get("events", []) if e.get("event_type") == "twin.snapshot"]
    if not snapshots:
        return None
    snapshots.sort(key=lambda e: (e["observed_at_utc"], e["actor_id"], e["sequence"], e["event_id"]))
    latest_time = snapshots[-1]["observed_at_utc"]
    concurrent = [e for e in snapshots if e["observed_at_utc"] == latest_time]
    distinct = {_canonical(e["payload"]) for e in concurrent}
    return {"snapshot": dict(snapshots[-1]["payload"]), "observed_at_utc": latest_time,
        "evidence_type": snapshots[-1]["evidence_type"],
        "concurrent_snapshot_count": len(concurrent), "requires_review": len(distinct) > 1}
