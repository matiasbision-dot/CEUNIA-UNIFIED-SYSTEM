import unittest

from ceunia.opportunity import OpportunityCandidate, assess_opportunity


class OpportunityAssessmentTests(unittest.TestCase):
    def candidate(self, **changes):
        values = dict(
            opportunity_id="opp-001",
            title="Reduce stockout friction",
            evidence_count=3,
            confidence=0.9,
            value=4.0,
            effort=2.0,
            risk=1.0,
            reversible=True,
        )
        values.update(changes)
        return OpportunityCandidate(**values)

    def test_sufficient_evidence_recommends_authorization_review_not_execution(self):
        result = assess_opportunity(self.candidate())
        self.assertEqual(result.action, "act")
        self.assertFalse(result.execution_authorized)
        self.assertIn("reauthorization_required", result.reasons[-1])

    def test_missing_evidence_requests_information(self):
        self.assertEqual(assess_opportunity(self.candidate(evidence_count=0)).action, "ask")

    def test_low_confidence_requests_information(self):
        self.assertEqual(assess_opportunity(self.candidate(confidence=0.3)).action, "ask")

    def test_medium_confidence_waits(self):
        self.assertEqual(assess_opportunity(self.candidate(confidence=0.6)).action, "wait")

    def test_elevated_reversible_risk_waits(self):
        self.assertEqual(assess_opportunity(self.candidate(risk=3.0)).action, "wait")

    def test_high_risk_abstains(self):
        self.assertEqual(assess_opportunity(self.candidate(risk=4.7)).action, "abstain")

    def test_irreversible_risk_abstains(self):
        self.assertEqual(assess_opportunity(self.candidate(risk=3.8, reversible=False)).action, "abstain")

    def test_irreversible_low_risk_waits_for_human_review(self):
        self.assertEqual(assess_opportunity(self.candidate(reversible=False)).action, "wait")

    def test_invalid_numeric_range_is_rejected(self):
        with self.assertRaises(ValueError):
            assess_opportunity(self.candidate(value=5.1))

    def test_confidence_above_one_is_rejected(self):
        with self.assertRaises(ValueError):
            assess_opportunity(self.candidate(confidence=1.1))

    def test_boolean_confidence_is_rejected(self):
        with self.assertRaises(ValueError):
            assess_opportunity(self.candidate(confidence=True))

    def test_nan_is_rejected(self):
        with self.assertRaises(ValueError):
            assess_opportunity(self.candidate(risk=float("nan")))

    def test_identifier_and_title_types_are_validated(self):
        for field, value in (("opportunity_id", None), ("opportunity_id", 7), ("title", None), ("title", [])):
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                assess_opportunity(self.candidate(**{field: value}))

    def test_confidence_threshold_boundaries(self):
        self.assertEqual(assess_opportunity(self.candidate(confidence=0.449999)).action, "ask")
        self.assertEqual(assess_opportunity(self.candidate(confidence=0.45)).action, "wait")
        self.assertEqual(assess_opportunity(self.candidate(confidence=0.749999)).action, "wait")
        self.assertEqual(assess_opportunity(self.candidate(confidence=0.75)).action, "act")

    def test_risk_threshold_boundaries(self):
        self.assertEqual(assess_opportunity(self.candidate(risk=2.5)).action, "act")
        self.assertEqual(assess_opportunity(self.candidate(risk=2.500001)).action, "wait")
        self.assertEqual(assess_opportunity(self.candidate(risk=3.5)).action, "wait")
        self.assertEqual(assess_opportunity(self.candidate(risk=4.499999)).action, "wait")
        self.assertEqual(assess_opportunity(self.candidate(risk=4.5)).action, "abstain")

    def test_dimensions_cannot_be_mutated(self):
        result = assess_opportunity(self.candidate())
        with self.assertRaises(TypeError):
            result.dimensions["risk"] = 5.0

    def test_no_execution_authority_is_ever_granted(self):
        for candidate in (self.candidate(), self.candidate(evidence_count=0), self.candidate(risk=5.0)):
            self.assertFalse(assess_opportunity(candidate).execution_authorized)


if __name__ == "__main__":
    unittest.main()
