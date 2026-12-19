from datetime import datetime, timezone, timedelta
import json

from ceunia.integration.temporal_offline_continuum import OfflineContinuum
from ceunia.integration.temporal_learning_bridge import (
    ImportDisposition, TemporalLearningBridge,
)
from ceunia.neogenesis_runtime import NeogenesisRuntime, EvidenceLevel


def stamp(minutes=0):
    return datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc) + timedelta(minutes=minutes)


def make_source():
    source = OfflineContinuum(device_id="edge-01")
    event = source.append(
        entity_id="avatar-01", base_version=0, event_type="state_update",
        payload={"presence": "offline", "energy": 0.7}, occurred_at=stamp(),
        event_id="evt-001",
    )
    return source, event


def test_import_preserves_full_source_envelope_and_unknown_evidence():
    source, event = make_source()
    target = NeogenesisRuntime()
    result = TemporalLearningBridge().import_event(source=source, event=event, target=target)

    assert result.disposition == ImportDisposition.IMPORTED
    assert target.verify_chain()
    imported = target.events[0]
    envelope = json.loads(imported.content)
    assert envelope["source_event_hash"] == event.event_hash
    assert envelope["source_logical_tick"] == event.logical_tick
    assert envelope["payload"] == {"presence": "offline", "energy": 0.7}
    assert imported.evidence_level == EvidenceLevel.UNKNOWN.value
    assert imported.kind == "observation"


def test_import_is_idempotent_by_deterministic_target_id():
    source, event = make_source()
    target = NeogenesisRuntime()
    bridge = TemporalLearningBridge()
    first = bridge.import_event(source=source, event=event, target=target)
    second = bridge.import_event(source=source, event=event, target=target)

    assert first.disposition == ImportDisposition.IMPORTED
    assert second.disposition == ImportDisposition.ALREADY_IMPORTED
    assert len(target.events) == 1


def test_invalid_source_chain_fails_closed():
    source, event = make_source()
    source._events[0] = source._events[0].__class__(
        **{**source._events[0].__dict__, "payload": {"tampered": True}}
    )
    result = TemporalLearningBridge().import_event(
        source=source, event=event, target=NeogenesisRuntime()
    )
    assert result.disposition == ImportDisposition.BLOCKED_INVALID_SOURCE_CHAIN


def test_out_of_order_timestamp_is_not_rewritten_or_imported():
    source, event = make_source()
    target = NeogenesisRuntime()
    target.observe(event_id="existing", occurred_at=stamp(10).isoformat(),
                   content="existing target event")
    result = TemporalLearningBridge().import_event(source=source, event=event, target=target)

    assert result.disposition == ImportDisposition.BLOCKED_OUT_OF_ORDER_TIME
    assert len(target.events) == 1
    assert target.events[0].occurred_at.endswith("Z")


def test_invalid_target_chain_fails_closed():
    from dataclasses import replace
    source, event = make_source()
    target = NeogenesisRuntime()
    target.observe(event_id="existing", occurred_at=stamp().isoformat(), content="original")
    target._events[0] = replace(target.events[0], content="tampered")
    result = TemporalLearningBridge().import_event(source=source, event=event, target=target)
    assert result.disposition == ImportDisposition.BLOCKED_INVALID_TARGET_CHAIN
    assert len(target.events) == 1


def test_bridge_never_promotes_evidence_or_executes_actions():
    source, event = make_source()
    target = NeogenesisRuntime()
    TemporalLearningBridge().import_event(source=source, event=event, target=target)
    envelope = json.loads(target.events[0].content)

    assert target.events[0].evidence_level == "unknown"
    assert envelope["evidence_promotion"] == "NOT_AUTHORIZED_BY_BRIDGE"
    assert envelope["action_execution"] == "NOT_PERFORMED"
