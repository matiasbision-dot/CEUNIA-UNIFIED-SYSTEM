from ceunia.integration.biochron_twin import (
    append_event, create_twin, estimate_keratin_growth, latest_snapshot,
    make_event, reconcile_ledgers,
)

def _ledger():
    return create_twin("twin-demo", created_at_utc="2026-12-20T00:00:00Z", actor_id="device-a")

def test_growth_projection_is_simulated_and_time_based():
    result = estimate_keratin_growth(baseline_at_utc="2026-12-01T00:00:00Z",
                                     observed_at_utc="2027-01-01T00:00:00Z")
    assert result["evidence_type"] == "simulated"
    assert result["hair_length_delta_mm"] > result["fingernail_length_delta_mm"]
    assert result["clinical_use"] is False

def test_event_append_is_immutable_and_idempotent():
    ledger = _ledger()
    event = make_event(twin_id="twin-demo", actor_id="device-a", sequence=1,
        observed_at_utc="2026-12-20T01:00:00Z", event_type="twin.snapshot",
        payload={"avatar_version": 1}, evidence_type="measured")
    updated = append_event(ledger, event)
    assert ledger["events"] == []
    assert len(updated["events"]) == 1
    assert append_event(updated, event)["ledger_sha256"] == updated["ledger_sha256"]

def test_reconciliation_unions_offline_events_and_flags_divergence():
    local, remote = _ledger(), _ledger()
    a = make_event(twin_id="twin-demo", actor_id="device-a", sequence=1,
        observed_at_utc="2026-12-20T02:00:00Z", event_type="twin.snapshot",
        payload={"state": "offline-a"})
    b = make_event(twin_id="twin-demo", actor_id="device-b", sequence=1,
        observed_at_utc="2026-12-20T02:00:00Z", event_type="twin.snapshot",
        payload={"state": "offline-b"})
    merged = reconcile_ledgers(append_event(local, a), append_event(remote, b),
                               synced_at_utc="2026-12-20T03:00:00Z")
    assert len(merged["events"]) == 2
    assert latest_snapshot(merged)["requires_review"] is True

def test_reconciliation_deduplicates_same_event():
    ledger = _ledger()
    event = make_event(twin_id="twin-demo", actor_id="device-a", sequence=1,
        observed_at_utc="2026-12-20T01:00:00Z", event_type="note", payload={"value": "same"})
    one = append_event(ledger, event)
    assert len(reconcile_ledgers(one, one, synced_at_utc="2026-12-20T02:00:00Z")["events"]) == 1

def test_tampered_event_is_rejected_during_reconciliation():
    import pytest
    ledger = _ledger()
    event = make_event(twin_id="twin-demo", actor_id="device-a", sequence=1,
        observed_at_utc="2026-12-20T01:00:00Z", event_type="note", payload={"value": "original"})
    valid = append_event(ledger, event)
    tampered = dict(valid)
    tampered["events"] = [dict(valid["events"][0])]
    tampered["events"][0]["payload"] = {"value": "tampered"}
    tampered["ledger_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="ledger_integrity_check_failed"):
        reconcile_ledgers(valid, tampered, synced_at_utc="2026-12-20T02:00:00Z")


def test_tampered_event_with_recomputed_ledger_hash_is_rejected():
    import pytest
    import hashlib, json
    ledger = _ledger()
    event = make_event(twin_id="twin-demo", actor_id="device-a", sequence=1,
        observed_at_utc="2026-12-20T01:00:00Z", event_type="note", payload={"value": "original"})
    valid = append_event(ledger, event)
    tampered = dict(valid)
    tampered["events"] = [dict(valid["events"][0])]
    tampered["events"][0]["payload"] = {"value": "tampered"}
    body = {k: v for k, v in tampered.items() if k != "ledger_sha256"}
    tampered["ledger_sha256"] = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
    ).hexdigest()
    with pytest.raises(ValueError, match="event_id_integrity_check_failed"):
        reconcile_ledgers(valid, tampered, synced_at_utc="2026-12-20T02:00:00Z")

def test_growth_rejects_reverse_time_and_invalid_rate():
    import pytest
    with pytest.raises(ValueError):
        estimate_keratin_growth(baseline_at_utc="2026-12-21T00:00:00Z",
                                observed_at_utc="2026-12-20T00:00:00Z")
    with pytest.raises(ValueError):
        estimate_keratin_growth(baseline_at_utc="2026-12-20T00:00:00Z",
                                observed_at_utc="2026-12-21T00:00:00Z",
                                hair_rate_mm_per_month=-1)
