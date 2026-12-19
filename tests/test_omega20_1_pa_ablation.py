import unittest
from experiments.ceunia_omega20_1_pa_ablation import ARMS, run_ablation


class Omega201AblationTests(unittest.TestCase):
    def test_reproducible(self):
        self.assertEqual(run_ablation(2, 20)["sha256"], run_ablation(2, 20)["sha256"])

    def test_four_arms_and_trial_counts(self):
        report = run_ablation(2, 20)
        self.assertEqual(tuple(report["arms"]), ARMS)
        for item in report["metrics"].values():
            self.assertEqual(item["n"], 40)

    def test_paired_comparisons_complete(self):
        report = run_ablation(3, 20)
        for item in report["paired_seed_comparisons_vs_A0"].values():
            self.assertEqual(item["n_paired_seeds"], 3)
            self.assertEqual(len(item["seed_level_deltas"]), 3)

    def test_pa_intervention_rate_bounded(self):
        report = run_ablation(2, 20)
        for arm in ("A2_disagreement_gated_mean", "A3_history_gated_pa"):
            rate = report["metrics"][arm]["pa_intervention_rate"]
            self.assertGreaterEqual(rate, 0)
            self.assertLessEqual(rate, 1)

    def test_synthetic_limit_explicit(self):
        self.assertEqual(run_ablation(2, 20)["evidence_class"], "SYNTHETIC_ABLATION")

    def test_invalid_design_rejected(self):
        with self.assertRaises(ValueError):
            run_ablation(1, 20)
        with self.assertRaises(ValueError):
            run_ablation(True, 20)
        with self.assertRaises(ValueError):
            run_ablation(2, False)


if __name__ == "__main__":
    unittest.main()
