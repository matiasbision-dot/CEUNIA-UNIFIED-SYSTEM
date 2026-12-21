import unittest
from ceunia.robust_contextual_selector import ContextCandidateSummary, RobustRecommendation, select_robust_configuration

def candidate(name="potercia", **overrides):
    values = dict(name=name, context="delayed_coupling", seed_count=2000, sample_count=400000,
        mean_relative_gain=0.20, ci_lower=0.15, ci_upper=0.25, ci_confidence=0.95, positive_seed_fraction=0.80,
        incremental_cost=0.10, risk=0.10, inertia=0.20, evidence_refs=("run://omega40k/summary",))
    values.update(overrides)
    return ContextCandidateSummary(**values)

class RobustSelectorTests(unittest.TestCase):
    def test_selects_robust_candidate(self):
        result = select_robust_configuration([candidate()], context="delayed_coupling")
        self.assertEqual(result.recommendation, RobustRecommendation.SELECT_CANDIDATE)
        self.assertEqual(result.candidate_name, "potercia")
        self.assertEqual(result.authorization_status, "not_granted")
        self.assertEqual(result.execution_status, "not_executed")
    def test_waits_without_context_evidence(self):
        self.assertEqual(select_robust_configuration([candidate()], context="smooth").recommendation, RobustRecommendation.WAIT_FOR_EVIDENCE)
    def test_baseline_when_interval_does_not_clear_threshold(self):
        result = select_robust_configuration([candidate(ci_lower=0.009)], context="delayed_coupling")
        self.assertEqual(result.recommendation, RobustRecommendation.KEEP_BASELINE)
    def test_rejects_inconsistent_seed_improvements(self):
        result = select_robust_configuration([candidate(positive_seed_fraction=0.59)], context="delayed_coupling")
        self.assertIn("improvement_not_consistent_across_seeds", result.reasons)
    def test_rejects_insufficient_seeds(self):
        result = select_robust_configuration([candidate(seed_count=29)], context="delayed_coupling")
        self.assertIn("insufficient_independent_seeds", result.reasons)
    def test_rejects_cost_risk_and_inertia(self):
        result = select_robust_configuration([candidate(incremental_cost=0.3, risk=0.4, inertia=0.9)], context="delayed_coupling")
        self.assertEqual(result.recommendation, RobustRecommendation.KEEP_BASELINE)
        self.assertIn("incremental_cost_above_limit", result.reasons)
        self.assertIn("risk_above_limit", result.reasons)
        self.assertIn("inertia_above_limit", result.reasons)
    def test_prefers_stronger_lower_confidence_bound(self):
        result = select_robust_configuration([candidate("weaker", ci_lower=0.08), candidate("stronger", ci_lower=0.12)], context="delayed_coupling")
        self.assertEqual(result.candidate_name, "stronger")
    def test_requires_explicit_cost_risk_inertia_and_evidence(self):
        with self.assertRaises(TypeError):
            ContextCandidateSummary(name="x", context="c", seed_count=50, sample_count=100, mean_relative_gain=0.1, ci_lower=0.05, ci_upper=0.2, ci_confidence=0.95, positive_seed_fraction=0.8)
        with self.assertRaisesRegex(ValueError, "at_least_one_evidence_ref_required"):
            candidate(evidence_refs=())
    def test_requires_95_percent_interval(self):
        with self.assertRaisesRegex(ValueError, "ci_confidence_must_be_0_95"):
            candidate(ci_confidence=0.90)
    def test_rejects_invalid_interval(self):
        with self.assertRaisesRegex(ValueError, "ci_lower_must_not_exceed_ci_upper"):
            candidate(ci_lower=0.3, ci_upper=0.2)

if __name__ == "__main__": unittest.main()
