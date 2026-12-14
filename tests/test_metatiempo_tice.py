import unittest
from datetime import datetime, timedelta, timezone

from ceunia.integration.metatiempo_tice import (
    BINARY_DOUBLING,
    TESLA_FIBONACCI,
    EquinoxAnchor,
    InteractionTemporalMetrics,
    tice_coordinates,
    validate_anchor_set,
    validate_sequences,
)


class MetaTiempoTICETests(unittest.TestCase):
    def test_canonical_sequences_and_recurrences(self):
        self.assertEqual(BINARY_DOUBLING, (1, 2, 4, 8, 16, 32, 64))
        self.assertEqual(TESLA_FIBONACCI, (3, 6, 9, 15, 24, 39, 63))
        self.assertTrue(validate_sequences())

    def test_seven_paired_superperiods_and_terminal_gap(self):
        coordinates = tice_coordinates()
        self.assertEqual(len(coordinates), 7)
        self.assertEqual(coordinates[-1].binary_value, 64)
        self.assertEqual(coordinates[-1].additive_value, 63)
        self.assertEqual(coordinates[-1].difference, 1)
        self.assertEqual(
            [item.difference for item in coordinates],
            [-2, -4, -5, -7, -8, -7, 1],
        )

    def test_equinox_anchor_normalizes_to_utc(self):
        anchor = EquinoxAnchor(
            "eq-2027-03", "march_equinox",
            datetime(2027, 3, 20, 12, 0, tzinfo=timezone(timedelta(hours=-3))),
            "declared-ephemeris-reference", 1.0,
        )
        self.assertEqual(anchor.occurred_at_utc.hour, 15)
        self.assertEqual(len(validate_anchor_set((anchor,))), 1)

    def test_equinox_requires_source_and_supported_event(self):
        anchor = EquinoxAnchor(
            "eq", "solstice", datetime(2027, 3, 20, tzinfo=timezone.utc),
            "", 0.0,
        )
        with self.assertRaisesRegex(ValueError, "event_id_and_source_required"):
            anchor.validate()

    def test_equinox_rejects_naive_timestamp(self):
        anchor = EquinoxAnchor(
            "eq", "march_equinox", datetime(2027, 3, 20), "ephemeris", 1.0,
        )
        with self.assertRaisesRegex(ValueError, "timezone_aware"):
            anchor.validate()

    def test_interaction_metrics_are_observable_and_reproducible(self):
        metrics = InteractionTemporalMetrics(
            elapsed_seconds=300, word_count=700,
            state_transition_count=14, learning_event_count=3,
        )
        self.assertAlmostEqual(metrics.words_per_minute, 140.0)
        self.assertAlmostEqual(metrics.state_transitions_per_minute, 2.8)
        self.assertAlmostEqual(metrics.learning_events_per_minute, 0.6)
        self.assertAlmostEqual(metrics.state_transitions_per_100_words, 2.0)

    def test_zero_duration_is_rejected(self):
        metrics = InteractionTemporalMetrics(0, 10, 1, 0)
        with self.assertRaisesRegex(ValueError, "elapsed_seconds_must_be_positive"):
            _ = metrics.words_per_minute

    def test_negative_counts_are_rejected(self):
        metrics = InteractionTemporalMetrics(10, -1, 0, 0)
        with self.assertRaisesRegex(ValueError, "counts_cannot_be_negative"):
            metrics.validate()


if __name__ == "__main__":
    unittest.main()
