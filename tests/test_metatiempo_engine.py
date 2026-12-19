import unittest
from datetime import datetime, timedelta, timezone
from math import inf, nan

from ceunia.integration.metatiempo_engine import (
    EquinoxAnchor,
    InteractionTemporalMetrics,
    aggregate_interactions,
    canonical_coordinates,
    generate_additive_recurrence,
    generate_doubling,
    pair_sequences,
    validate_anchor_set,
)


class MetaTiempoScalableTests(unittest.TestCase):
    def test_canonical_sequences_are_preserved(self):
        self.assertEqual(generate_doubling(), (1, 2, 4, 8, 16, 32, 64))
        self.assertEqual(generate_additive_recurrence(), (3, 6, 9, 15, 24, 39, 63))
        coords = canonical_coordinates()
        self.assertEqual(len(coords), 7)
        self.assertEqual(coords[-1].difference, 1)
        self.assertAlmostEqual(coords[-1].ratio, 64 / 63)

    def test_sequence_generators_scale_beyond_seven(self):
        self.assertEqual(generate_doubling(seed=2, count=10)[-1], 1024)
        self.assertEqual(
            generate_additive_recurrence(2, 5, 8),
            (2, 5, 7, 12, 19, 31, 50, 81),
        )

    def test_generators_reject_invalid_inputs(self):
        for args in ((0, 3), (-1, 3), (True, 3), (1, 0)):
            with self.assertRaises(ValueError):
                generate_doubling(*args)
        with self.assertRaises(ValueError):
            generate_additive_recurrence(3, 6, -2)

    def test_pairing_rejects_length_mismatch_instead_of_truncating(self):
        with self.assertRaisesRegex(ValueError, "sequence_lengths_must_match"):
            pair_sequences((1, 2, 4), (3, 6))

    def test_pairing_rejects_zero_or_boolean_values(self):
        with self.assertRaises(ValueError):
            pair_sequences((1, 0), (3, 6))
        with self.assertRaises(ValueError):
            pair_sequences((1, True), (3, 6))

    def test_equinox_anchor_timezone_offset_and_ordering(self):
        a = EquinoxAnchor(
            "eq-b", "september_equinox",
            datetime(2027, 9, 23, 12, tzinfo=timezone.utc), "ephemeris", 0.5,
        )
        b = EquinoxAnchor(
            "eq-a", "march_equinox",
            datetime(2027, 3, 20, 12, tzinfo=timezone(timedelta(hours=-3))),
            "ephemeris", 0.5,
        )
        ordered = validate_anchor_set((a, b))
        self.assertEqual([x.event_id for x in ordered], ["eq-a", "eq-b"])
        self.assertEqual(
            b.offset_from(datetime(2027, 3, 20, 15, tzinfo=timezone.utc)), 0
        )

    def test_equinox_anchor_rejects_duplicate_ids_and_nonfinite_uncertainty(self):
        a = EquinoxAnchor(
            "eq-a", "march_equinox", datetime(2027, 3, 20, tzinfo=timezone.utc),
            "ephemeris", nan,
        )
        with self.assertRaisesRegex(ValueError, "uncertainty_must_be_finite"):
            a.validate()
        b = EquinoxAnchor(
            "eq-a", "march_equinox", datetime(2027, 3, 20, tzinfo=timezone.utc),
            "ephemeris", 0.0,
        )
        with self.assertRaisesRegex(ValueError, "duplicate_equinox_event_id"):
            validate_anchor_set((b, b))

    def test_interaction_metrics_reject_nan_and_invalid_count_types(self):
        with self.assertRaises(ValueError):
            InteractionTemporalMetrics(nan, 1, 1, 0).validate()
        with self.assertRaises(ValueError):
            InteractionTemporalMetrics(1, True, 1, 0).validate()
        with self.assertRaises(ValueError):
            InteractionTemporalMetrics(inf, 1, 1, 0).validate()

    def test_aggregate_windows_sums_counts_and_duration(self):
        a = InteractionTemporalMetrics(60, 100, 4, 1)
        b = InteractionTemporalMetrics(120, 200, 8, 2)
        total = aggregate_interactions((a, b))
        self.assertEqual(total.elapsed_seconds, 180)
        self.assertEqual(total.word_count, 300)
        self.assertEqual(total.state_transition_count, 12)
        self.assertEqual(total.learning_event_count, 3)
        self.assertEqual(total.state_transitions_per_100_words, 4.0)

    def test_anchor_set_rejects_wrong_item_type(self):
        with self.assertRaisesRegex(ValueError, "anchors_must_be_equinox_anchor_instances"):
            validate_anchor_set((object(),))

    def test_aggregate_rejects_wrong_window_type(self):
        with self.assertRaisesRegex(ValueError, "windows_must_be_interaction_temporal_metrics"):
            aggregate_interactions((object(),))

    def test_aggregate_rejects_empty_windows(self):
        with self.assertRaisesRegex(ValueError, "at_least_one_window_required"):
            aggregate_interactions(())


if __name__ == "__main__":
    unittest.main()
