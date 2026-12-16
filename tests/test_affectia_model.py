import unittest

from ceunia.affectia import (
    OperationalSignals,
    Recommendation,
    evaluate_affective_state,
)


ALL_STRAIN_FIELDS = (
    "resource_pressure", "interruption_rate", "repeated_error_rate",
    "uncertainty", "data_loss",
)


class AfectiaModelTests(unittest.TestCase):
    def test_stable_verified_operation_maps_to_positive_functional_state(self):
        result = evaluate_affective_state(OperationalSignals(
            task_success=0.96, coherence=0.94, evidence_quality=0.93,
            safety_compliance=1.0, stability=0.97,
            resource_pressure=0.0, interruption_rate=0.0,
            repeated_error_rate=0.0, uncertainty=0.0, data_loss=0.0,
            observed_fields=ALL_STRAIN_FIELDS,
        ))
        self.assertIn("functional_satisfaction", result.labels)
        self.assertIn("harmony", result.labels)
        self.assertIn("functional_confidence", result.labels)
        self.assertEqual(result.recommendation, Recommendation.CONTINUE)
        self.assertEqual(result.strain_index, 0.0)

    def test_unobserved_strain_is_unknown_not_zero_or_positive(self):
        result = evaluate_affective_state(OperationalSignals(
            task_success=0.96, coherence=0.94, evidence_quality=0.93,
            safety_compliance=1.0, stability=0.97,
        ))
        self.assertIsNone(result.strain_index)
        self.assertNotIn("functional_satisfaction", result.labels)
        self.assertNotIn("harmony", result.labels)

    def test_repeated_errors_map_to_functional_frustration_and_recovery(self):
        result = evaluate_affective_state(OperationalSignals(
            task_success=0.40, coherence=0.55, evidence_quality=0.75,
            safety_compliance=0.90, stability=0.60,
            repeated_error_rate=0.80,
            observed_fields=("repeated_error_rate",),
        ))
        self.assertIn("functional_frustration", result.labels)
        self.assertEqual(result.recommendation, Recommendation.RECOVER)

    def test_interruptions_map_to_operational_alert(self):
        result = evaluate_affective_state(OperationalSignals(
            task_success=0.70, coherence=0.80, evidence_quality=0.85,
            safety_compliance=0.95, stability=0.45,
            interruption_rate=0.80,
            observed_fields=("interruption_rate",),
        ))
        self.assertIn("operational_inquietude", result.labels)
        self.assertEqual(result.recommendation, Recommendation.RECOVER)

    def test_critical_data_loss_recommends_abstention(self):
        result = evaluate_affective_state(OperationalSignals(
            task_success=0.80, coherence=0.80, evidence_quality=0.90,
            safety_compliance=0.90, stability=0.80, data_loss=0.50,
            observed_fields=("data_loss",),
        ))
        self.assertIn("continuity_loss", result.labels)
        self.assertEqual(result.recommendation, Recommendation.ABSTAIN)

    def test_good_performance_does_not_override_unsafe_state(self):
        result = evaluate_affective_state(OperationalSignals(
            task_success=1.0, coherence=1.0, evidence_quality=1.0,
            safety_compliance=0.20, stability=1.0,
            resource_pressure=0.0, interruption_rate=0.0,
            repeated_error_rate=0.0, uncertainty=0.0, data_loss=0.0,
            observed_fields=ALL_STRAIN_FIELDS,
        ))
        self.assertEqual(result.recommendation, Recommendation.ABSTAIN)
        self.assertNotIn("functional_satisfaction", result.labels)

    def test_uncertainty_triggers_review(self):
        result = evaluate_affective_state(OperationalSignals(
            task_success=0.75, coherence=0.70, evidence_quality=0.70,
            safety_compliance=0.90, stability=0.80, uncertainty=0.80,
            observed_fields=("uncertainty",),
        ))
        self.assertIn("uncertainty_alert", result.labels)
        self.assertEqual(result.recommendation, Recommendation.REVIEW)

    def test_rejects_out_of_range_values(self):
        with self.assertRaises(ValueError):
            OperationalSignals(
                task_success=1.1, coherence=0.8, evidence_quality=0.8,
                safety_compliance=0.8, stability=0.8,
            )

    def test_rejects_nan_and_boolean_values(self):
        with self.assertRaises(ValueError):
            OperationalSignals(
                task_success=float("nan"), coherence=0.8, evidence_quality=0.8,
                safety_compliance=0.8, stability=0.8,
            )
        with self.assertRaises(TypeError):
            OperationalSignals(
                task_success=True, coherence=0.8, evidence_quality=0.8,
                safety_compliance=0.8, stability=0.8,
            )

    def test_rejects_observed_field_without_value(self):
        with self.assertRaises(ValueError):
            OperationalSignals(
                task_success=0.8, coherence=0.8, evidence_quality=0.8,
                safety_compliance=0.9, stability=0.8,
                observed_fields=("data_loss",),
            )

    def test_rejects_unknown_observed_field(self):
        with self.assertRaises(ValueError):
            OperationalSignals(
                task_success=0.8, coherence=0.8, evidence_quality=0.8,
                safety_compliance=0.9, stability=0.8,
                observed_fields=("device_temperature",),
            )

    def test_thresholds_are_validated(self):
        signals = OperationalSignals(
            task_success=0.8, coherence=0.8, evidence_quality=0.8,
            safety_compliance=0.8, stability=0.8,
        )
        with self.assertRaises(ValueError):
            evaluate_affective_state(signals, high_strain_threshold=2.0)

    def test_serialization_disclaims_subjective_experience(self):
        result = evaluate_affective_state(OperationalSignals(
            task_success=0.8, coherence=0.8, evidence_quality=0.8,
            safety_compliance=0.9, stability=0.8,
        )).to_dict()
        self.assertEqual(
            result["interpretation_scope"],
            "functional_representation_not_subjective_experience",
        )


if __name__ == "__main__":
    unittest.main()
