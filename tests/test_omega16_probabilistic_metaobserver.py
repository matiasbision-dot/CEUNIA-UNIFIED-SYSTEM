import unittest

from ceunia.omega16_probabilistic_metaobserver import (
    PatternObservation, ProbabilisticPatternMetaobserver,
)


class TestProbabilisticPatternMetaobserver(unittest.TestCase):
    def setUp(self):
        self.obs = [
            PatternObservation("o1", {"weather": "dry", "sector": "A"},
                               ("early_signal", "review"), True, "observed"),
            PatternObservation("o2", {"weather": "dry", "sector": "A"},
                               ("early_signal", "review"), True, "observed"),
            PatternObservation("o3", {"weather": "dry", "sector": "A"},
                               ("early_signal", "review"), False, "observed"),
            PatternObservation("s1", {"weather": "dry", "sector": "A"},
                               ("early_signal", "review"), True, "simulated"),
            PatternObservation("s2", {"weather": "dry", "sector": "A"},
                               ("early_signal", "review"), True, "simulated"),
        ]

    def test_observed_and_simulated_evidence_are_separate(self):
        estimates = ProbabilisticPatternMetaobserver().estimate(self.obs)
        self.assertEqual({e.source for e in estimates}, {"observed", "simulated"})
        observed = next(e for e in estimates if e.source == "observed")
        simulated = next(e for e in estimates if e.source == "simulated")
        self.assertEqual((observed.successes, observed.trials), (2, 3))
        self.assertEqual((simulated.successes, simulated.trials), (2, 2))
        self.assertAlmostEqual(observed.probability_mean, 3 / 5)
        self.assertAlmostEqual(simulated.probability_mean, 3 / 4)

    def test_rare_patterns_are_not_reported(self):
        one = self.obs[:1]
        self.assertEqual(ProbabilisticPatternMetaobserver().estimate(one), [])

    def test_transfer_requires_context_similarity(self):
        observer = ProbabilisticPatternMetaobserver(minimum_similarity=0.5)
        close = observer.assess_transfer(self.obs, {"weather": "dry"})
        far = observer.assess_transfer(self.obs, {"weather": "wet", "sector": "B"})
        self.assertTrue(all(item.eligible for item in close))
        self.assertTrue(all(not item.eligible for item in far))

    def test_duplicate_ids_are_rejected(self):
        duplicate = self.obs + [self.obs[0]]
        with self.assertRaisesRegex(ValueError, "duplicate observation_id"):
            ProbabilisticPatternMetaobserver().estimate(duplicate)

    def test_invalid_source_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "source"):
            PatternObservation("x", {}, ("p",), True, "guess")

    def test_minimum_support_must_prevent_singletons(self):
        with self.assertRaisesRegex(ValueError, "at least 2"):
            ProbabilisticPatternMetaobserver(minimum_support=1)

    def test_strict_context_and_outcome_types(self):
        with self.assertRaisesRegex(ValueError, "context keys and values"):
            PatternObservation("bad-context", {"sector": 7}, ("signal",), True, "observed")
        with self.assertRaisesRegex(ValueError, "outcome must be boolean"):
            PatternObservation("bad-outcome", {"sector": "A"}, ("signal",), 1, "observed")

    def test_strict_thresholds_and_input_types(self):
        with self.assertRaises(ValueError):
            ProbabilisticPatternMetaobserver(minimum_support=True)
        with self.assertRaises(ValueError):
            ProbabilisticPatternMetaobserver(minimum_similarity=float("nan"))
        with self.assertRaisesRegex(ValueError, "PatternObservation"):
            ProbabilisticPatternMetaobserver().estimate([object()])

    def test_interval_is_bounded(self):
        estimate = ProbabilisticPatternMetaobserver().estimate(self.obs)[0]
        low, high = estimate.interval_95
        self.assertGreaterEqual(low, 0.0)
        self.assertLessEqual(high, 1.0)
        self.assertLessEqual(low, high)


if __name__ == "__main__":
    unittest.main()
