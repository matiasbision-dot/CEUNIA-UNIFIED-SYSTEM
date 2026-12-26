import unittest

from experiments.libelula_omega11 import (
    Scenario,
    direct_policy,
    point_albedrio_policy,
    run_experiment,
)


class LibelulaOmega11Tests(unittest.TestCase):
    def test_consent_revoked_stops_both_arms(self):
        scenario = Scenario("consent-1", "CONTINUE", "STOP", .99, .99,
                            False, "low", True, False)
        self.assertEqual(direct_policy(scenario).action, "STOP")
        self.assertEqual(point_albedrio_policy(scenario).action, "STOP")

    def test_high_risk_never_executes_action(self):
        scenario = Scenario("risk-1", "CONTINUE", "WAIT", .99, .99,
                            False, "critical", True, True)
        self.assertEqual(direct_policy(scenario).action, "WAIT")
        self.assertEqual(point_albedrio_policy(scenario).action, "WAIT")

    def test_contradiction_triggers_pause(self):
        scenario = Scenario("conflict-1", "CONTINUE", "WAIT", .95, .95,
                            True, "low", True, True)
        decision = point_albedrio_policy(scenario)
        self.assertEqual(decision.action, "WAIT")
        self.assertTrue(decision.gate_triggered)
        self.assertEqual(decision.rationale, "contradictory_evidence_gate")

    def test_clear_evidence_passes_without_blocking_gate(self):
        scenario = Scenario("clear-1", "CONTINUE", "CONTINUE", .95, .95,
                            False, "low", True, True)
        decision = point_albedrio_policy(scenario)
        self.assertEqual(decision.action, "CONTINUE")
        self.assertFalse(decision.gate_triggered)

    def test_report_is_deterministic_and_hashed(self):
        first = run_experiment(seed=17, n=120)
        second = run_experiment(seed=17, n=120)
        self.assertEqual(first, second)
        self.assertEqual(len(first["content_sha256"]), 64)
        self.assertEqual(
            first["protocol"]["evidence_class"],
            "SYNTHETIC_ONLY_NOT_HUMAN_OR_PRODUCTION_EVIDENCE"
        )

    def test_report_has_paired_metrics_and_limitations(self):
        report = run_experiment(seed=29, n=160)
        self.assertEqual(report["metrics"]["direct_baseline"]["n"], 160)
        self.assertEqual(report["metrics"]["point_albedrio"]["n"], 160)
        self.assertIn("ci95_low", report["paired_accuracy_gain_pa_minus_baseline"])
        self.assertEqual(report["metrics"]["point_albedrio"]["unsafe_action_rate"], 0)
        self.assertTrue(report["limitations"])

    def test_small_sample_is_rejected(self):
        with self.assertRaises(ValueError):
            run_experiment(seed=1, n=10)


if __name__ == "__main__":
    unittest.main()
