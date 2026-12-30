import unittest
from scripts.ceunia_metric_evaluator import evaluate, evaluate_one

class MetricEvaluatorTests(unittest.TestCase):
    def row(self, **kwargs):
        base = {"observation_id":"obs-1","metric_id":"S-VAL","family":"serendipia",
                "numerator":8,"denominator":10,"unit":"ratio","window":"2026-W51",
                "task_id":"task-a","baseline_id":"base-1","method_version":"1.0",
                "timestamp":"2026-12-20T12:00:00Z","evidence_refs":["cer:event-1"]}
        base.update(kwargs)
        return base

    def test_ratio_computed(self):
        result = evaluate_one(self.row())
        self.assertEqual(result["status"], "MEASURED")
        self.assertAlmostEqual(result["value"], 0.8)

    def test_zero_denominator_is_unknown_not_zero(self):
        result = evaluate_one(self.row(denominator=0))
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["reason"], "zero_denominator")

    def test_missing_numerator_is_unknown(self):
        result = evaluate_one(self.row(numerator=None))
        self.assertEqual(result["status"], "UNKNOWN")

    def test_negative_denominator_invalid(self):
        result = evaluate_one(self.row(denominator=-1))
        self.assertEqual(result["status"], "INVALID")

    def test_boolean_numerator_is_invalid(self):
        result = evaluate_one(self.row(numerator=True))
        self.assertEqual(result["status"], "INVALID")

    def test_nan_denominator_is_invalid(self):
        result = evaluate_one(self.row(denominator=float("nan")))
        self.assertEqual(result["status"], "INVALID")

    def test_non_object_observation_is_invalid(self):
        result = evaluate_one(["not", "an", "observation"])
        self.assertEqual(result["status"], "INVALID")

    def test_non_finite_cost_is_invalid(self):
        result = evaluate_one(self.row(metric_id="MS-COST", value=float("inf")))
        self.assertEqual(result["status"], "INVALID")

    def test_ratio_above_one_is_invalid(self):
        result = evaluate_one(self.row(numerator=11, denominator=10))
        self.assertEqual(result["status"], "INVALID")
        self.assertEqual(result["reason"], "ratio_numerator_exceeds_denominator")

    def test_negative_numerator_is_invalid(self):
        result = evaluate_one(self.row(numerator=-1))
        self.assertEqual(result["status"], "INVALID")
        self.assertEqual(result["reason"], "negative_numerator")

    def test_missing_comparability_context_is_invalid(self):
        result = evaluate_one(self.row(task_id=""))
        self.assertEqual(result["status"], "INVALID")
        self.assertEqual(result["reason"], "missing_comparability_context")

    def test_no_composite_score(self):
        report = evaluate([self.row()])
        self.assertIsNone(report["composite_score"])
        self.assertEqual(report["summary"]["S-VAL"]["measured"], 1)
        self.assertIsNone(report["summary"]["S-VAL"]["mean"])

    def test_cost_requires_explicit_value(self):
        result = evaluate_one(self.row(metric_id="MS-COST", value=None))
        self.assertEqual(result["status"], "UNKNOWN")

if __name__ == "__main__":
    unittest.main()
