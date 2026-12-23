"""Minimal deterministic SOMNIA core; no hardware access or medical inference."""
from __future__ import annotations

from datetime import datetime
from typing import Any

EVENT_TYPES = {
    "OBSERVATION", "ESTIMATE", "PROPOSAL", "AUTHORIZATION",
    "ACTION", "OUTCOME", "INCIDENT",
}
DATA_STATUSES = {"synthetic", "observed", "user_reported", "imported", "derived"}
CONSENT_SCOPES = {"local_only", "device_import", "external_transfer"}
QUALITY = {"unknown", "low", "medium", "high", "invalid"}


def validate_event(event: dict[str, Any]) -> None:
    required = {
        "event_id", "timestamp", "source", "event_type",
        "data_status", "consent_scope", "schema_version",
    }
    missing = required - event.keys()
    if missing:
        raise ValueError(f"missing required fields: {sorted(missing)}")
    if event["event_type"] not in EVENT_TYPES:
        raise ValueError("unsupported event_type")
    if event["data_status"] not in DATA_STATUSES:
        raise ValueError("unsupported data_status")
    if event["consent_scope"] not in CONSENT_SCOPES:
        raise ValueError("unsupported consent_scope")
    if event["schema_version"] != "0.1":
        raise ValueError("unsupported schema_version")
    try:
        datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
    except (AttributeError, ValueError) as exc:
        raise ValueError("timestamp must be ISO-8601") from exc
    if "quality" in event and event["quality"] not in QUALITY:
        raise ValueError("unsupported quality")
    if event.get("quality") == "invalid":
        raise ValueError("invalid-quality events cannot drive adaptation")


def propose_environment_action(
    *,
    signal_quality: str,
    consented: bool,
    requested_action: str,
    within_user_bounds: bool,
    device_available: bool,
) -> str:
    """Return a decision label; this function never operates hardware."""
    if signal_quality not in {"high", "medium"} or not device_available:
        return "ABSTAIN"
    if not consented:
        return "ASK_PERMISSION"
    if requested_action not in {"LIGHT_ADJUST", "AUDIO_START", "CLIMATE_ADJUST"}:
        return "ABSTAIN"
    if not within_user_bounds:
        return "ABSTAIN"
    return "AUTHORIZE_BOUNDED_ENVIRONMENT_ACTION"
