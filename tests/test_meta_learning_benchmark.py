import unittest

from experiments.meta_learning_benchmark import (
    evaluate_policy,
    run_seed,
    select_context_policy,
    select_latest_context_policy,
)


class MetaLearningBenchmarkTests(unittest.TestCase):
    def test_context_policy_learns_distinct_family_regime_choices(self):
        rows = [
            ("1", "logic", "stable", {"alpha": 0.1, "beta": 0.4}),
            ("2", "logic", "stable", {"alpha": 0.2, "beta": 0.3}),
            ("3", "creative", "stable", {"alpha": 0.5, "beta": 0.2}),
            ("4", "creative", "stable", {"alpha": 0.4, "beta": 0.3}),
        ]
        policy, fallback = select_context_policy(rows, fallback="alpha")
        self.assertEqual(policy[("logic", "stable")], "alpha")
        self.assertEqual(policy[("creative", "stable")], "beta")
        self.assertEqual(fallback, "alpha")

    def test_latest_context_adaptation_uses_latest_matching_context(self):
        rows = [
            ("1", "logic", "stable", {"alpha": 0.1, "beta": 0.5}),
            ("2", "logic", "stable", {"alpha": 0.6, "beta": 0.2}),
            ("3", "creative", "shift", {"alpha": 0.7, "beta": 0.3}),
        ]
        policy, fallback = select_latest_context_policy(rows, fallback="alpha")
        self.assertEqual(policy[("logic", "stable")], "beta")
        self.assertEqual(policy[("creative", "shift")], "beta")
        self.assertEqual(fallback, "alpha")

    def test_unseen_context_uses_frozen_fallback(self):
        policy = {("logic", "stable"): "beta"}
        rows = [("x", "transfer", "shift", {"alpha": 0.2, "beta": 0.5})]
        result = evaluate_policy(rows, policy, "alpha")
        self.assertEqual(result["mean_loss"], 0.2)
        self.assertEqual(result["fallback_tasks"], 1)

    def test_seed_run_is_deterministic_and_reports_transfer_fallback(self):
        first = run_seed(7)
        second = run_seed(7)
        self.assertEqual(first, second)
        self.assertGreater(first["meta_learning_context"]["transfer_fallback_tasks"], 0)


if __name__ == "__main__":
    unittest.main()
