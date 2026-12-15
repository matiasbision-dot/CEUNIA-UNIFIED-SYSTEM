import unittest

from ceunia_integrations.quality_gates import (
    IntegrationEvidence,
    IntegrationMetrics,
    evaluate_integration_quality,
)


class IntegrationQualityGateTests(unittest.TestCase):
    def evidence(self, **overrides):
        values = dict(
            compatibility=0.98,
            contract_coverage=0.99,
            reliability=0.995,
            error_rate=0.005,
            security_review_passed=True,
            provenance_complete=True,
            baseline=IntegrationMetrics(
                success_rate=0.970, p95_latency_ms=200, cost_per_1000_operations_usd=1.00
            ),
            candidate=IntegrationMetrics(
                success_rate=0.985, p95_latency_ms=170, cost_per_1000_operations_usd=0.90
            ),
        )
        values.update(overrides)
        return IntegrationEvidence(**values)

    def test_candidate_passes_with_quality_and_observable_improvement(self):
        result = evaluate_integration_quality(self.evidence())
        self.assertTrue(result.eligible)
        self.assertEqual(
            set(result.improvements),
            {"success_rate", "p95_latency_ms", "cost_per_1000_operations_usd"},
        )
        self.assertEqual(result.blockers, ())

    def test_security_failure_blocks_even_with_high_score(self):
        result = evaluate_integration_quality(
            self.evidence(security_review_passed=False)
        )
        self.assertFalse(result.eligible)
        self.assertIn("security_review_not_passed", result.blockers)

    def test_incomplete_provenance_blocks(self):
        result = evaluate_integration_quality(
            self.evidence(provenance_complete=False)
        )
        self.assertFalse(result.eligible)
        self.assertIn("provenance_incomplete", result.blockers)

    def test_quality_floor_blocks_candidate(self):
        result = evaluate_integration_quality(self.evidence(compatibility=0.89))
        self.assertFalse(result.eligible)
        self.assertIn("compatibility_below_0_90", result.blockers)

    def test_large_operational_regression_blocks_candidate(self):
        result = evaluate_integration_quality(
            self.evidence(
                candidate=IntegrationMetrics(
                    success_rate=0.970,
                    p95_latency_ms=260,
                    cost_per_1000_operations_usd=0.90,
                )
            )
        )
        self.assertFalse(result.eligible)
        self.assertIn("operational_regression_above_5_percent", result.blockers)

    def test_exactly_five_percent_regression_is_not_over_limit(self):
        result = evaluate_integration_quality(
            self.evidence(
                candidate=IntegrationMetrics(
                    success_rate=0.970,
                    p95_latency_ms=210,
                    cost_per_1000_operations_usd=0.90,
                )
            )
        )
        self.assertTrue(result.eligible)
        self.assertNotIn("operational_regression_above_5_percent", result.blockers)

    def test_exactly_one_percent_improvement_does_not_meet_strict_gate(self):
        baseline = IntegrationMetrics(
            success_rate=0.50, p95_latency_ms=100, cost_per_1000_operations_usd=100
        )
        candidate = IntegrationMetrics(
            success_rate=0.50, p95_latency_ms=99, cost_per_1000_operations_usd=100
        )
        result = evaluate_integration_quality(
            self.evidence(baseline=baseline, candidate=candidate)
        )
        self.assertFalse(result.eligible)
        self.assertIn("no_observable_improvement_above_1_percent", result.blockers)

    def test_no_observable_improvement_blocks_candidate(self):
        same = IntegrationMetrics(
            success_rate=0.970, p95_latency_ms=200, cost_per_1000_operations_usd=1.00
        )
        result = evaluate_integration_quality(
            self.evidence(baseline=same, candidate=same)
        )
        self.assertFalse(result.eligible)
        self.assertIn("no_observable_improvement_above_1_percent", result.blockers)

    def test_small_regression_can_pass_if_other_metric_improves(self):
        result = evaluate_integration_quality(
            self.evidence(
                candidate=IntegrationMetrics(
                    success_rate=0.970,
                    p95_latency_ms=205,
                    cost_per_1000_operations_usd=0.90,
                )
            )
        )
        self.assertTrue(result.eligible)
        self.assertIn("cost_per_1000_operations_usd", result.improvements)

    def test_zero_baseline_cost_does_not_claim_cost_improvement(self):
        baseline = IntegrationMetrics(
            success_rate=0.970, p95_latency_ms=200, cost_per_1000_operations_usd=0
        )
        candidate = IntegrationMetrics(
            success_rate=0.970, p95_latency_ms=170, cost_per_1000_operations_usd=0
        )
        result = evaluate_integration_quality(
            self.evidence(baseline=baseline, candidate=candidate)
        )
        self.assertTrue(result.eligible)
        self.assertNotIn("cost_per_1000_operations_usd", result.improvements)

    def test_non_finite_rate_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "compatibility_must_be_between_zero_and_one"):
            evaluate_integration_quality(self.evidence(compatibility=float("nan")))

    def test_negative_cost_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "candidate_cost_per_1000_operations_usd_must_be_nonnegative_finite"):
            evaluate_integration_quality(
                self.evidence(
                    candidate=IntegrationMetrics(
                        success_rate=0.975,
                        p95_latency_ms=170,
                        cost_per_1000_operations_usd=-0.1,
                    )
                )
            )

    def test_boolean_is_not_accepted_as_numeric_rate(self):
        with self.assertRaisesRegex(ValueError, "reliability_must_be_numeric"):
            evaluate_integration_quality(self.evidence(reliability=True))

    def test_boolean_security_flag_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "security_review_passed_must_be_boolean"):
            evaluate_integration_quality(self.evidence(security_review_passed=1))


if __name__ == "__main__":
    unittest.main()
