import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "ceunia" / "commercial_rubric.py"
SPEC = importlib.util.spec_from_file_location("ceunia_commercial_rubric_under_test", MODULE_PATH)
RUBRIC = importlib.util.module_from_spec(SPEC)
assert SPEC is not None and SPEC.loader is not None
SPEC.loader.exec_module(RUBRIC)

HYPOTHESES = RUBRIC.HYPOTHESES
WEIGHT_TOTAL = RUBRIC.WEIGHT_TOTAL
WEIGHTS = RUBRIC.WEIGHTS
run = RUBRIC.run
weighted_score = RUBRIC.weighted_score


class CommercialRubricTests(unittest.TestCase):
    def test_normalized_weights_sum_to_one(self):
        self.assertAlmostEqual(sum(WEIGHTS.values()), 1.0, places=12)
        self.assertAlmostEqual(WEIGHT_TOTAL, 0.98, places=12)

    def test_scores_are_on_a_true_one_to_five_scale(self):
        score = weighted_score(HYPOTHESES["AI evaluation + audit observatory"]["scores"])
        self.assertGreaterEqual(score, 1.0)
        self.assertLessEqual(score, 5.0)
        self.assertAlmostEqual(score, 4.3316326531, places=8)

    def test_invalid_score_rejected(self):
        with self.assertRaises(ValueError):
            weighted_score({"buyer_pain": 6})

    def test_monte_carlo_is_reproducible_and_not_market_probability(self):
        first = run(seed=123, n_sim=100)
        second = run(seed=123, n_sim=100)
        self.assertEqual(first["report_sha256"], second["report_sha256"])
        self.assertIn("not a real-world probability", first["interpretation"])
        self.assertEqual(first["recommended_first_experiment_hypothesis"],
                         "AI evaluation + audit observatory")


if __name__ == "__main__":
    unittest.main()
