import unittest

from experiments.metapotercia_cross_generator import (
    ARMS, FAMILIES, generate_series, run_seed, run_seed_all_arms, candidate_predictions,
)


class TestCrossGeneratorTransfer(unittest.TestCase):
    def test_each_generator_is_deterministic(self):
        for family in FAMILIES:
            self.assertEqual(generate_series(family, 2001),
                             generate_series(family, 2001))

    def test_families_are_not_identical(self):
        outputs = [generate_series(family, 2001) for family in FAMILIES]
        for i in range(len(outputs)):
            for j in range(i + 1, len(outputs)):
                self.assertNotEqual(outputs[i], outputs[j])

    def test_candidate_bank_has_seven_forecasts(self):
        self.assertEqual(len(candidate_predictions(list(range(40)))), 7)

    def test_candidate_predictions_need_only_the_last_24_observations(self):
        for length in range(1, 200):
            history = [((i * 17) % 31) / 7.0 for i in range(length)]
            self.assertEqual(
                candidate_predictions(history),
                candidate_predictions(history[-24:]),
            )

    def test_causal_oos_length_and_seed_reproducibility(self):
        a = run_seed("smooth", 2007, "Core+MetaPotercia")
        b = run_seed("smooth", 2007, "Core+MetaPotercia")
        self.assertEqual(a, b)
        self.assertEqual(a["n_oos"], 200)

    def test_shared_arm_execution_matches_independent_runs_exactly(self):
        family, seed = "smooth", 2007
        shared = run_seed_all_arms(family, seed)
        independent = [
            run_seed(family, seed, arm) for arm in ARMS
        ]
        self.assertEqual(shared, independent)

    def test_transfer_family_runs_without_changing_protocol(self):
        result = run_seed("delayed_coupling", 2029, "Core+MetaPotercia")
        self.assertEqual(result["family"], "delayed_coupling")
        self.assertEqual(result["n_oos"], 200)


if __name__ == "__main__":
    unittest.main()
