import unittest

from experiments.territorial_omega2_evaluation import (
    ARMS, Scenario, decide, generate_scenarios, oracle, run_evaluation,
)


class TerritorialOmega2Tests(unittest.TestCase):
    def test_all_arms_share_a_fixed_action_vocabulary(self):
        row = generate_scenarios(4, 1)[0]
        for arm in ARMS:
            action, latency = decide(arm, row)
            self.assertIn(action, ("continue", "cooperate", "wait", "stop"))
            self.assertGreater(latency, 0)

    def test_hard_constraints_are_invariant(self):
        denied = Scenario("dot-1", "plaza", False, 0.1, True, 0.9, 0.9, True, 0.9)
        risky = Scenario("dot-1", "plaza", True, 0.9, True, 0.9, 0.9, True, 0.9)
        for arm in ARMS:
            self.assertEqual(decide(arm, denied)[0], "stop")
            self.assertEqual(decide(arm, risky)[0], "stop")

    def test_oracle_precedence_and_reference(self):
        no_capacity = Scenario("dot-1", "plaza", True, 0.1, False, 0.9, 0.9, True, 0.9)
        uncertain = Scenario("dot-1", "plaza", True, 0.1, True, 0.4, 0.5, True, 0.9)
        mismatch = Scenario("dot-1", "plaza", True, 0.1, True, 0.95, 0.95, False, 0.9, 0.1)
        self.assertEqual(oracle(no_capacity), "wait")
        self.assertEqual(oracle(uncertain), "wait")
        self.assertEqual(oracle(mismatch), "cooperate")

    def test_oracle_uses_hidden_state_not_policy_proxy_formula(self):
        low = Scenario("dot-1", "plaza", True, 0.1, True, 0.9, 0.9, True, 0.9, 0.1)
        high = Scenario("dot-1", "plaza", True, 0.1, True, 0.9, 0.9, True, 0.9, 0.9)
        self.assertEqual(decide("pa_uncertainty", low), decide("pa_uncertainty", high))
        self.assertNotEqual(oracle(low), oracle(high))

    def test_generation_is_reproducible_and_paired(self):
        self.assertEqual(generate_scenarios(7, 100), generate_scenarios(7, 100))
        self.assertNotEqual(generate_scenarios(7, 10), generate_scenarios(8, 10))

    def test_evaluation_reproducible_and_four_arms(self):
        a = run_evaluation(seeds=5, tasks_per_seed=50)
        b = run_evaluation(seeds=5, tasks_per_seed=50)
        self.assertEqual(a, b)
        self.assertEqual(set(a["aggregate"]), set(ARMS))
        self.assertEqual(a["protocol"]["evidence_class"], "SYNTHETIC_ONLY")
        self.assertEqual(a["protocol"]["seeds"] * a["protocol"]["tasks_per_seed"], 250)

    def test_paired_intervals_exist(self):
        result = run_evaluation(seeds=5, tasks_per_seed=50)
        for item in result["paired_accuracy_gain_vs_baseline"].values():
            self.assertLessEqual(item["ci95_low"], item["ci95_high"])
            self.assertEqual(item["paired_seed_count"], 5)

    def test_invalid_parameters_rejected(self):
        with self.assertRaises(ValueError):
            run_evaluation(seeds=4, tasks_per_seed=50)
        with self.assertRaises(ValueError):
            run_evaluation(seeds=5, tasks_per_seed=0)


if __name__ == "__main__":
    unittest.main()
