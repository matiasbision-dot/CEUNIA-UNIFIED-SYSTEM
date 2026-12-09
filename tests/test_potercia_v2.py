import unittest

import numpy as np

from experiments.potercia_v2 import (
    PoterciaV2, candidates, generate_series, run_seed,
)


class TestPoterciaV2(unittest.TestCase):
    def test_potercia_uses_performance_and_temporal_stability(self):
        self.assertEqual(PoterciaV2._potercia([]), 0.5)
        stable = [0.1] * 16
        unstable = [0.1] * 8 + [0.5] * 8
        self.assertGreater(PoterciaV2._potercia(stable),
                           PoterciaV2._potercia(unstable))

    def test_candidate_specific_signal_changes_decision_scores(self):
        core = PoterciaV2(False, False)
        pot = PoterciaV2(True, False)
        for i, state in enumerate(core.states):
            values = ([0.02] * 16 if i == 0 else
                      [0.03 + i * 0.01] * 16)
            state.errors = values[:]
            pot.states[i].errors = values[:]
        base_decision = core.decide()
        pot_decision = pot.decide()
        self.assertNotEqual(base_decision.final_scores,
                            pot_decision.final_scores)
        self.assertTrue(any(
            abs(a - b) > 1e-12
            for a, b in zip(base_decision.final_scores, pot_decision.final_scores)
        ))

    def test_meta_potercia_only_has_independent_decision_path(self):
        system = PoterciaV2(False, True)
        for i, state in enumerate(system.states):
            state.errors = [0.05 + 0.01 * i] * 16
            state.previous_potercia = 0.2 + 0.05 * i
        decision = system.decide()
        self.assertTrue(any(abs(x) > 1e-12 for x in decision.meta_potercia))
        self.assertNotEqual(decision.final_scores, decision.base_scores)

    def test_oos_trace_records_decision_before_target_reveal(self):
        result = run_seed(0, "Core+Potercia+MetaPotercia")
        oos = [row for row in result["trace"] if row["stage"] == "oos"]
        self.assertEqual(len(oos), 200)
        self.assertTrue(all(row["target_revealed_after_choice"] for row in oos))
        self.assertEqual([row["t"] for row in oos], list(range(520, 720)))

    def test_generator_and_candidates_are_deterministic(self):
        a = generate_series(7)
        b = generate_series(7)
        np.testing.assert_array_equal(a, b)
        self.assertEqual(len(candidates(a[:40])), 6)


if __name__ == "__main__":
    unittest.main()
