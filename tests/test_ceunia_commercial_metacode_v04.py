import unittest

from commercial.ceunia_commercial_metacode_v04 import (
    HYPOTHESES, WEIGHTS, run, sha, weighted_score,
)


class CommercialMetaCodeTests(unittest.TestCase):
    def test_weights_are_normalized_and_dimensions_match(self):
        self.assertAlmostEqual(sum(WEIGHTS.values()), 1.0)
        for item in HYPOTHESES.values():
            score = weighted_score(item["scores"])
            self.assertGreaterEqual(score, 1.0)
            self.assertLessEqual(score, 5.0)

    def test_invalid_simulation_budget_rejected(self):
        for value in (0, -1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                run(seed=1, n_sim=value)

    def test_invalid_seed_rejected(self):
        with self.assertRaises(ValueError):
            run(seed=True, n_sim=10)

    def test_malformed_rubric_rejected(self):
        with self.assertRaisesRegex(ValueError, "dimensions"):
            weighted_score({"a": 4.0}, {"b": 1.0})
        with self.assertRaisesRegex(ValueError, "sum_to_one"):
            weighted_score({"a": 4.0}, {"a": 0.5})

    def test_report_is_deterministic_and_hash_recomputable(self):
        first = run(seed=2026, n_sim=1000)
        second = run(seed=2026, n_sim=1000)
        self.assertEqual(first, second)
        digest = first["report_sha256"]
        content = dict(first)
        content.pop("report_sha256")
        self.assertEqual(digest, sha(content))

    def test_report_labels_assumptions_not_market_evidence(self):
        report = run(seed=7, n_sim=100)
        limitations = " ".join(report["limitations"]).lower()
        self.assertIn("unvalidated assumptions", limitations)
        self.assertIn("it does not estimate real market probabilities", limitations)
        self.assertIn("pricing_hypothesis_usd_not_validated", report["candidate_results"][0])


if __name__ == "__main__":
    unittest.main()
