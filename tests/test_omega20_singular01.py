import unittest
from experiments.ceunia_omega20_singular01 import (
    CONDITIONS, run_benchmark
)


class Omega20Singular01Tests(unittest.TestCase):
    def test_reproducible_digest_and_metrics(self):
        a = run_benchmark(seeds=2, episodes=20)
        b = run_benchmark(seeds=2, episodes=20)
        self.assertEqual(a["sha256"], b["sha256"])
        self.assertEqual(a["metrics"], b["metrics"])

    def test_all_five_conditions_and_expected_trial_counts(self):
        report = run_benchmark(seeds=2, episodes=20)
        self.assertEqual(tuple(report["conditions"]), CONDITIONS)
        for metrics in report["metrics"].values():
            self.assertEqual(metrics["n"], 40)

    def test_paired_seed_comparisons_are_complete(self):
        report = run_benchmark(seeds=3, episodes=20)
        for condition in CONDITIONS[1:]:
            item = report["paired_seed_comparisons_vs_C0"][condition]
            self.assertEqual(item["n_paired_seeds"], 3)
            self.assertEqual(len(item["seed_level_deltas"]), 3)

    def test_pa_is_consultative_and_costs_are_positive(self):
        report = run_benchmark(seeds=2, episodes=20)
        pa = report["metrics"]["C4_multi_meta_admin_pa"]
        self.assertGreaterEqual(pa["intervention_rate"], 0.0)
        self.assertLessEqual(pa["intervention_rate"], 1.0)
        self.assertGreater(pa["mean_cost_units"], 0.0)
        self.assertGreater(pa["mean_latency_units"], 0.0)

    def test_synthetic_only_evidence_class(self):
        report = run_benchmark(seeds=2, episodes=20)
        self.assertEqual(report["evidence_class"], "SYNTHETIC_PROTOCOL_REHEARSAL")
        self.assertTrue(any("consciousness" in x for x in report["limitations"]))

    def test_shared_error_is_not_applicable_outside_multi_conditions(self):
        report = run_benchmark(seeds=2, episodes=20)
        self.assertIsNone(report["metrics"]["C0_individual"]["shared_error_rate"])
        self.assertIsNone(report["metrics"]["C1_accumulative_memory"]["shared_error_rate"])
        self.assertIsNotNone(report["metrics"]["C3_multi_no_admin"]["shared_error_rate"])

    def test_invalid_design_rejected(self):
        with self.assertRaises(ValueError):
            run_benchmark(seeds=1, episodes=20)
        with self.assertRaises(ValueError):
            run_benchmark(seeds=2, episodes=21)
        with self.assertRaises(ValueError):
            run_benchmark(seeds=True, episodes=20)
        with self.assertRaises(ValueError):
            run_benchmark(seeds=2, episodes=True)


if __name__ == "__main__":
    unittest.main()
