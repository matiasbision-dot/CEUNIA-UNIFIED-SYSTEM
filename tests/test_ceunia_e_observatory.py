import unittest

from experiments.ceunia_e_metacode_v04 import (
    AdaptiveEnsemble,
    CompletedWindowDriftDetector,
    EventLedger,
    canonical_hash,
    make_stream,
    run_one,
    run_suite,
)


class DriftDetectorTests(unittest.TestCase):
    def test_only_completed_windows_are_evaluated(self):
        detector = CompletedWindowDriftDetector(window=4, threshold=0.1)
        for value in (0.1, 0.1, 0.1):
            self.assertFalse(detector.observe(value))
        self.assertEqual(detector.completed_windows, 0)
        self.assertFalse(detector.observe(0.1))
        self.assertEqual(detector.completed_windows, 1)

    def test_two_consecutive_non_overlapping_bad_windows_required(self):
        detector = CompletedWindowDriftDetector(window=2, threshold=0.1)
        self.assertFalse(detector.observe(0.1))
        self.assertFalse(detector.observe(0.1))  # reference window
        self.assertFalse(detector.observe(0.5))
        self.assertFalse(detector.observe(0.5))  # first bad window
        self.assertFalse(detector.observe(0.5))
        self.assertTrue(detector.observe(0.5))   # second bad window

    def test_invalid_losses_rejected(self):
        detector = CompletedWindowDriftDetector(window=2)
        for value in (float("nan"), float("inf"), -1.0):
            with self.subTest(value=value), self.assertRaises(ValueError):
                detector.observe(value)


class EvidenceLedgerTests(unittest.TestCase):
    def test_hash_chain_detects_event_tampering(self):
        ledger = EventLedger()
        ledger.append("prediction_committed", {"step": 1, "p": 0.4})
        ledger.append("label_revealed_and_updated", {"step": 1, "label": 1})
        self.assertTrue(ledger.verify())
        ledger.events[0]["payload"]["p"] = 0.9
        self.assertFalse(ledger.verify())

    def test_canonical_hash_is_order_independent_for_mapping_keys(self):
        self.assertEqual(canonical_hash({"a": 1, "b": 2}), canonical_hash({"b": 2, "a": 1}))


class ObservatoryTests(unittest.TestCase):
    def test_synthetic_stream_is_deterministic(self):
        self.assertEqual(make_stream(100, 2026), make_stream(100, 2026))

    def test_prediction_commit_precedes_label_update(self):
        model = AdaptiveEnsemble()
        model.step(0.25, 1, 0)
        self.assertEqual([e["type"] for e in model.ledger.events],
                         ["prediction_committed", "label_revealed", "learning_update"])
        self.assertNotIn("label", model.ledger.events[0]["payload"])

    def test_ablation_suite_runs_and_preserves_hash_chains(self):
        result = run_one(20261018, n=200)
        self.assertEqual(len(result["models"]), 5)
        self.assertTrue(all(row["hash_chain_valid"] for row in result["models"].values()))

    def test_suite_reports_paired_uncertainty(self):
        result = run_suite(seed_start=20261018, seeds=3, n=200)
        self.assertEqual(result["total_observations"], 600)
        self.assertIn("ci95_low", result["models"]["drift_aware_full"]["paired_gain_vs_single"])
        self.assertFalse(result["real_world_predictive_claim"])


if __name__ == "__main__":
    unittest.main()
