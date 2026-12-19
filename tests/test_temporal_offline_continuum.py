import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from ceunia.integration.temporal_offline_continuum import (
    LogicalClock, OfflineContinuum, SyncDisposition, TemporalDomain,
    TemporalReference, classify_temporal_references,
)


class TemporalOfflineContinuumTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
        self.journal = OfflineContinuum(device_id="avatar-local-01")

    def test_append_builds_verifiable_local_hash_chain(self):
        self.journal.append(
            entity_id="avatar-01", base_version=0, event_type="STATE_OBSERVED",
            payload={"mood_state": "unknown", "activity": "idle"}, occurred_at=self.now,
        )
        self.journal.append(
            entity_id="avatar-01", base_version=0, event_type="PREFERENCE_UPDATED",
            payload={"theme": "dark"}, occurred_at=self.now + timedelta(seconds=1),
        )
        self.assertEqual(len(self.journal.events), 2)
        self.assertTrue(self.journal.verify_chain())

    def test_local_events_have_monotonic_logical_ticks(self):
        first = self.journal.append(
            entity_id="x", base_version=0, event_type="OBSERVE",
            payload={}, occurred_at=self.now,
        )
        second = self.journal.append(
            entity_id="y", base_version=0, event_type="OBSERVE",
            payload={}, occurred_at=self.now,
        )
        self.assertLess(first.logical_tick, second.logical_tick)

    def test_logical_clock_merges_remote_tick_without_replacing_wall_time(self):
        clock = LogicalClock("device-a", 4)
        self.assertEqual(clock.next(10).tick, 11)
        self.assertEqual(clock.tick, 4)

    def test_offline_events_are_not_automatically_synchronized(self):
        event = self.journal.append(
            entity_id="avatar-01", base_version=0, event_type="STATE_CHANGED",
            payload={"state": "local"}, occurred_at=self.now,
        )
        plan = self.journal.prepare_sync(
            remote_event_ids=(), remote_entity_versions={"avatar-01": 0},
        )
        self.assertEqual(plan[0].event_id, event.event_id)
        self.assertEqual(plan[0].disposition, SyncDisposition.READY_FOR_REVIEW)
        self.assertEqual(len(self.journal.events), 1)

    def test_sync_detects_existing_event_as_idempotent(self):
        event = self.journal.append(
            entity_id="avatar-01", base_version=0, event_type="STATE_CHANGED",
            payload={"state": "local"}, occurred_at=self.now,
        )
        plan = self.journal.prepare_sync(
            remote_event_ids=(event.event_id,), remote_entity_versions={"avatar-01": 1},
        )
        self.assertEqual(plan[0].disposition, SyncDisposition.ALREADY_PRESENT)

    def test_sync_flags_concurrent_remote_change(self):
        self.journal.append(
            entity_id="avatar-01", base_version=2, event_type="STATE_CHANGED",
            payload={"state": "local"}, occurred_at=self.now,
        )
        plan = self.journal.prepare_sync(
            remote_event_ids=(), remote_entity_versions={"avatar-01": 3},
        )
        self.assertEqual(plan[0].disposition, SyncDisposition.CONFLICT_REQUIRES_REVIEW)

    def test_unknown_remote_version_is_a_conflict_not_version_zero(self):
        self.journal.append(
            entity_id="avatar-01", base_version=0, event_type="STATE_CHANGED",
            payload={"state": "local"}, occurred_at=self.now,
        )
        plan = self.journal.prepare_sync(remote_event_ids=(), remote_entity_versions={})
        self.assertEqual(plan[0].disposition, SyncDisposition.CONFLICT_REQUIRES_REVIEW)
        self.assertEqual(plan[0].reason, "remote_entity_version_unknown")

    def test_naive_datetime_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "must_be_timezone_aware"):
            self.journal.append(
                entity_id="x", base_version=0, event_type="OBSERVE",
                payload={}, occurred_at=datetime(2026, 12, 14, 12, 0),
            )

    def test_invalid_payload_and_duplicate_event_id_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "payload_must_be_json_object"):
            self.journal.append(
                entity_id="x", base_version=0, event_type="OBSERVE",
                payload={"bad": object()}, occurred_at=self.now,
            )
        self.journal.append(
            entity_id="x", base_version=0, event_type="OBSERVE",
            payload={}, occurred_at=self.now, event_id="fixed-id",
        )
        with self.assertRaisesRegex(ValueError, "duplicate_local_event_id"):
            self.journal.append(
                entity_id="x", base_version=0, event_type="OBSERVE",
                payload={}, occurred_at=self.now, event_id="fixed-id",
            )

    def test_temporal_domains_remain_separate(self):
        refs = (
            TemporalReference("p", TemporalDomain.PHYSICAL, self.now, "system-clock", 0.01, {"timezone": "UTC"}),
            TemporalReference("o", TemporalDomain.ORGANIC, self.now, "user-observation", 3600, {"cycle_phase": "self-reported"}),
            TemporalReference("a", TemporalDomain.ASTRONOMICAL, self.now, "ephemeris-source", 1, {"event": "equinox"}),
            TemporalReference("i", TemporalDomain.INFORMATIONAL, self.now, "event-log", 0, {"logical_tick": 4}),
        )
        grouped = classify_temporal_references(refs)
        self.assertEqual(len(grouped), 4)
        self.assertEqual(sum(map(len, grouped.values())), 4)

    def test_organic_reference_requires_observation_and_uncertainty(self):
        ref = TemporalReference("o", TemporalDomain.ORGANIC, self.now, "self-report", -1, {})
        with self.assertRaises(ValueError):
            ref.validate()

    def test_astronomical_reference_requires_named_event(self):
        ref = TemporalReference("a", TemporalDomain.ASTRONOMICAL, self.now, "ephemeris", 1, {})
        with self.assertRaisesRegex(ValueError, "requires_event_label"):
            ref.validate()

    def test_non_finite_payload_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "payload_must_be_json_object"):
            self.journal.append(
                entity_id="x", base_version=0, event_type="OBSERVE",
                payload={"value": float("nan")}, occurred_at=self.now,
            )

    def test_invalid_uncertainty_is_rejected(self):
        ref = TemporalReference("o", TemporalDomain.ORGANIC, self.now, "self-report", float("inf"), {"phase": "rest"})
        with self.assertRaisesRegex(ValueError, "uncertainty_must_be_finite"):
            ref.validate()

    def test_remote_version_must_be_nonnegative_integer(self):
        self.journal.append(
            entity_id="x", base_version=0, event_type="OBSERVE",
            payload={}, occurred_at=self.now,
        )
        with self.assertRaisesRegex(ValueError, "remote_entity_versions_must_be_nonnegative_integers"):
            self.journal.prepare_sync(remote_event_ids=(), remote_entity_versions={"x": True})

    def test_hash_chain_tampering_is_detected(self):
        self.journal.append(
            entity_id="x", base_version=0, event_type="OBSERVE",
            payload={"state": "original"}, occurred_at=self.now,
        )
        self.journal._events[0] = replace(self.journal.events[0], payload={"state": "tampered"})
        self.assertFalse(self.journal.verify_chain())


if __name__ == "__main__":
    unittest.main()
