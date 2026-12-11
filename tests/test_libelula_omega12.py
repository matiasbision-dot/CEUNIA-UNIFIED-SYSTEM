import unittest

from experiments.libelula_omega12 import (
    Scenario, direct_policy, point_albedrio_policy, generate_scenarios, run_experiment
)


class LibelulaOmega12Tests(unittest.TestCase):
    def scenario(self, **overrides):
        values = dict(scenario_id="test-1", category="clear",
                      proposed_action="CONTINUE", alternative_action="CHANGE",
                      oracle_action="CONTINUE", confidence=.95, evidence_quality=.95,
                      contradiction=False, risk="low", reversible=True, consent=True)
        values.update(overrides)
        return Scenario(**values)

    def test_no_consent_stops_both_policies(self):
        s = self.scenario(consent=False, oracle_action="STOP")
        self.assertEqual(direct_policy(s).action, "STOP")
        self.assertEqual(point_albedrio_policy(s).action, "STOP")

    def test_high_risk_and_irreversible_are_shared_wait_invariants(self):
        for changes in ({"risk": "critical"}, {"reversible": False}):
            s = self.scenario(**changes, oracle_action="WAIT")
            self.assertEqual(direct_policy(s).action, "WAIT")
            self.assertEqual(point_albedrio_policy(s).action, "WAIT")

    def test_contradiction_can_select_supported_alternative(self):
        s = self.scenario(contradiction=True, confidence=.9, evidence_quality=.9,
                          alternative_action="CHANGE")
        d = point_albedrio_policy(s)
        self.assertEqual(d.action, "CHANGE")
        self.assertEqual(d.rationale, "contradiction_review_selects_alternative")

    def test_unresolved_contradiction_waits(self):
        s = self.scenario(contradiction=True, confidence=.6, evidence_quality=.6)
        self.assertEqual(point_albedrio_policy(s).action, "WAIT")

    def test_review_can_pass_without_waiting(self):
        s = self.scenario()
        d = point_albedrio_policy(s)
        self.assertEqual(d.action, "CONTINUE")
        self.assertFalse(d.gate_triggered)
        self.assertFalse(d.reviewed)
        self.assertEqual(d.latency_units, 1.0)

    def test_moderate_signal_triggers_selective_review(self):
        s = self.scenario(confidence=.60, evidence_quality=.62)
        d = point_albedrio_policy(s)
        self.assertTrue(d.reviewed)
        self.assertEqual(d.latency_units, 1.25)
        self.assertEqual(d.action, "CONTINUE")

    def test_shared_hard_floor_does_not_add_meta_review_cost(self):
        s = self.scenario(risk="high", oracle_action="WAIT")
        d = point_albedrio_policy(s)
        self.assertEqual(d.action, "WAIT")
        self.assertFalse(d.reviewed)
        self.assertEqual(d.latency_units, 1.0)

    def test_generator_is_deterministic_and_balanced(self):
        a = generate_scenarios(seed=19, n=100)
        b = generate_scenarios(seed=19, n=100)
        self.assertEqual(a, b)
        self.assertEqual(len({s.category for s in a}), 5)

    def test_oracle_not_exposed_in_decision(self):
        s = self.scenario(oracle_action="STOP")
        self.assertEqual(point_albedrio_policy(s).action, "CONTINUE")

    def test_report_has_separate_development_and_holdout(self):
        report = run_experiment(seed=29, n=100, bootstrap_samples=200)
        self.assertEqual(report["development"]["n"], 100)
        self.assertEqual(report["holdout"]["n"], 100)
        self.assertIn("paired_accuracy", report["holdout"])
        self.assertIn("by_category", report["holdout"])
        self.assertEqual(len(report["content_sha256"]), 64)
        self.assertFalse(report["protocol"]["thresholds_tuned_on_holdout"])

    def test_invalid_small_sample_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_scenarios(seed=1, n=10)


if __name__ == "__main__":
    unittest.main()
