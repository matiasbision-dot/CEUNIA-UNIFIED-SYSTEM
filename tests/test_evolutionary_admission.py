import unittest

from ceunia.evolutionary_admission import (
    AdmissionState, EvidenceKind, ImprovementProposal, assess_batch, assess_improvement,
)


def proposal(**changes):
    fields = dict(
        proposal_id="improvement-001",
        description="Reduce duplicate retrieval work",
        intended_benefit="Lower latency without reducing answer quality",
        evidence_kind=EvidenceKind.TEST,
        evidence_refs=("ci:run-123", "benchmark:artifact-456"),
        baseline_ref="baseline:main-abc",
        success_metric="p95_latency_ms with quality non-inferiority",
        measured_delta=-12.5,
        reproducible=True,
        cost_estimate="no new paid dependency",
        risk_review_ref="review:security-7",
        scope="local retrieval pipeline",
        known_limitations=("synthetic workload only",),
    )
    fields.update(changes)
    return ImprovementProposal(**fields)


class EvolutionaryAdmissionTests(unittest.TestCase):
    def test_complete_evidence_is_ready_for_review_not_auto_adopted(self):
        result = assess_improvement(proposal())
        self.assertEqual(result.state, AdmissionState.READY_FOR_REVIEW)
        self.assertFalse(result.promotion_authorized)
        self.assertFalse(result.execution_authorized)

    def test_simulation_is_experimental_only(self):
        result = assess_improvement(proposal(evidence_kind=EvidenceKind.SIMULATED))
        self.assertEqual(result.state, AdmissionState.EXPERIMENTAL_ONLY)

    def test_assertion_is_quarantined(self):
        result = assess_improvement(proposal(evidence_kind=EvidenceKind.ASSERTION))
        self.assertEqual(result.state, AdmissionState.QUARANTINED)

    def test_missing_baseline_and_cost_hold_admission(self):
        result = assess_improvement(proposal(
            baseline_ref="", cost_estimate="unknown", measured_delta=None,
        ))
        self.assertEqual(result.state, AdmissionState.HOLD)
        self.assertIn("missing_comparison_baseline", result.reasons)
        self.assertIn("cost_or_resource_impact_unknown", result.reasons)

    def test_non_reproducible_result_is_held(self):
        result = assess_improvement(proposal(reproducible=False))
        self.assertEqual(result.state, AdmissionState.HOLD)
        self.assertIn("reproducibility_not_demonstrated", result.reasons)

    def test_missing_baseline_is_a_hold_not_input_exception(self):
        result = assess_improvement(proposal(baseline_ref="", cost_estimate="unknown", measured_delta=None))
        self.assertEqual(result.state, AdmissionState.HOLD)
        self.assertIn("missing_comparison_baseline", result.reasons)
        self.assertIn("cost_or_resource_impact_unknown", result.reasons)

    def test_non_finite_delta_is_rejected(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "measured_delta_must_be_finite"):
                    assess_improvement(proposal(measured_delta=value))

    def test_boolean_delta_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "measured_delta_must_be_numeric_or_none"):
            assess_improvement(proposal(measured_delta=True))

    def test_reproducible_requires_boolean(self):
        with self.assertRaisesRegex(ValueError, "reproducible_must_be_bool"):
            assess_improvement(proposal(reproducible=1))

    def test_batch_rejects_duplicate_ids(self):
        with self.assertRaisesRegex(ValueError, "duplicate_proposal_id"):
            assess_batch((proposal(), proposal()))

    def test_complete_batch_keeps_separate_states(self):
        results = assess_batch((
            proposal(),
            proposal(proposal_id="simulation-1", evidence_kind=EvidenceKind.SIMULATED),
        ))
        self.assertEqual(
            tuple(item.state for item in results),
            (AdmissionState.READY_FOR_REVIEW, AdmissionState.EXPERIMENTAL_ONLY),
        )


if __name__ == "__main__":
    unittest.main()
