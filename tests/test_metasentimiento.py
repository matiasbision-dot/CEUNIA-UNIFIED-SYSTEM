import unittest

from ceunia.affectia import OperationalSignals, evaluate_affective_state
from ceunia.affectia.metasentimiento import reflect_on_assessment


ALL_STRAIN_FIELDS = (
    "resource_pressure", "interruption_rate", "repeated_error_rate",
    "uncertainty", "data_loss",
)


class MetaSentimientoTests(unittest.TestCase):
    def test_initial_observation_is_explicit(self):
        current = evaluate_affective_state(OperationalSignals(
            task_success=0.8, coherence=0.8, evidence_quality=0.8,
            safety_compliance=0.9, stability=0.8,
        ))
        result = reflect_on_assessment(current)
        self.assertEqual(result.trend, "initial")
        self.assertEqual(result.emerged_labels, current.labels)
        self.assertIsNone(result.strain_delta)
        self.assertIn("strain_unobserved", result.explanation)

    def test_improving_state_compares_against_previous(self):
        previous = evaluate_affective_state(OperationalSignals(
            task_success=0.5, coherence=0.6, evidence_quality=0.6,
            safety_compliance=0.9, stability=0.6, resource_pressure=0.0,
            interruption_rate=0.0, repeated_error_rate=0.3,
            uncertainty=0.0, data_loss=0.0,
            observed_fields=ALL_STRAIN_FIELDS,
        ))
        current = evaluate_affective_state(OperationalSignals(
            task_success=0.95, coherence=0.95, evidence_quality=0.95,
            safety_compliance=1.0, stability=0.95, resource_pressure=0.0,
            interruption_rate=0.0, repeated_error_rate=0.0,
            uncertainty=0.0, data_loss=0.0,
            observed_fields=ALL_STRAIN_FIELDS,
        ))
        result = reflect_on_assessment(current, previous)
        self.assertEqual(result.trend, "improving")
        self.assertGreater(result.positive_delta, 0)
        self.assertEqual(result.recommended_attention.value, "continue")

    def test_quality_improvement_does_not_hide_unobserved_strain(self):
        previous = evaluate_affective_state(OperationalSignals(
            task_success=0.5, coherence=0.6, evidence_quality=0.6,
            safety_compliance=0.9, stability=0.6,
        ))
        current = evaluate_affective_state(OperationalSignals(
            task_success=0.95, coherence=0.95, evidence_quality=0.95,
            safety_compliance=1.0, stability=0.95,
        ))
        result = reflect_on_assessment(current, previous)
        self.assertEqual(result.trend, "quality_improving_strain_unknown")
        self.assertIsNone(result.strain_delta)

    def test_degrading_state_detects_interruptions(self):
        previous = evaluate_affective_state(OperationalSignals(
            task_success=0.95, coherence=0.95, evidence_quality=0.95,
            safety_compliance=1.0, stability=0.95, resource_pressure=0.0,
            interruption_rate=0.0, repeated_error_rate=0.0,
            uncertainty=0.0, data_loss=0.0,
            observed_fields=ALL_STRAIN_FIELDS,
        ))
        current = evaluate_affective_state(OperationalSignals(
            task_success=0.4, coherence=0.5, evidence_quality=0.7,
            safety_compliance=0.9, stability=0.4, interruption_rate=0.8,
            observed_fields=("interruption_rate",),
        ))
        result = reflect_on_assessment(current, previous)
        self.assertEqual(result.trend, "degrading")
        self.assertIn("operational_inquietude", result.emerged_labels)
        self.assertEqual(result.recommended_attention.value, "recover")

    def test_abstention_is_not_downgraded_by_previous_continue(self):
        previous = evaluate_affective_state(OperationalSignals(
            task_success=0.95, coherence=0.95, evidence_quality=0.95,
            safety_compliance=1.0, stability=0.95, resource_pressure=0.0,
            interruption_rate=0.0, repeated_error_rate=0.0,
            uncertainty=0.0, data_loss=0.0,
            observed_fields=ALL_STRAIN_FIELDS,
        ))
        current = evaluate_affective_state(OperationalSignals(
            task_success=0.8, coherence=0.8, evidence_quality=0.9,
            safety_compliance=0.9, stability=0.8, data_loss=0.5,
            observed_fields=("data_loss",),
        ))
        result = reflect_on_assessment(current, previous)
        self.assertEqual(result.recommended_attention.value, "abstain")

    def test_serialization_marks_operational_scope(self):
        current = evaluate_affective_state(OperationalSignals(
            task_success=0.8, coherence=0.8, evidence_quality=0.8,
            safety_compliance=0.9, stability=0.8,
        ))
        result = reflect_on_assessment(current).to_dict()
        self.assertIn("not_subjective_experience", result["interpretation_scope"])


if __name__ == "__main__":
    unittest.main()
