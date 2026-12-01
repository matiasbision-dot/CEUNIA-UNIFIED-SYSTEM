import unittest

from experiments.ceunia_omega10_paired_protocol import run_benchmark


class Omega10PairedProtocolTests(unittest.TestCase):
    def test_protocol_is_deterministic_and_labels_synthetic_evidence(self):
        first = run_benchmark(seeds=3, tasks_per_seed=40)
        second = run_benchmark(seeds=3, tasks_per_seed=40)
        self.assertEqual(first["content_sha256"], second["content_sha256"])
        self.assertEqual(
            first["protocol"]["evidence_class"],
            "SYNTHETIC_ONLY_NOT_HUMAN_EVIDENCE",
        )

    def test_four_arms_share_equal_task_counts(self):
        result = run_benchmark(seeds=3, tasks_per_seed=40)
        self.assertEqual(len(result["aggregate"]), 4)
        self.assertEqual(
            {row["n_total"] for row in result["aggregate"].values()},
            {120},
        )

    def test_paired_comparisons_use_same_number_of_seeds(self):
        result = run_benchmark(seeds=4, tasks_per_seed=40)
        self.assertEqual(
            {row["paired_seed_count"] for row in result["paired_log_loss_gain_vs_human_proxy"].values()},
            {4},
        )

    def test_report_excludes_real_human_and_consciousness_claims(self):
        result = run_benchmark(seeds=3, tasks_per_seed=40)
        limitations = " ".join(result["limitations"]).lower()
        self.assertIn("synthetic", limitations)
        self.assertIn("consciousness", limitations)
        self.assertIn("real humans", limitations)

    def test_invalid_sample_sizes_are_rejected(self):
        with self.assertRaises(ValueError):
            run_benchmark(seeds=1, tasks_per_seed=40)
        with self.assertRaises(ValueError):
            run_benchmark(seeds=3, tasks_per_seed=10)


if __name__ == "__main__":
    unittest.main()
