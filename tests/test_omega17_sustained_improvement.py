import unittest

from ceunia.omega17_sustained_improvement import (
    EvaluationWindow, SustainedImprovementGate,
)


def good_windows(count=4):
    return [
        EvaluationWindow(
            window_id=f"w{i}", context_id=f"context-{i}",
            candidate_scores=tuple([0.9] * 24),
            standard_scores=tuple([0.7] * 24),
            direction="higher",
        )
        for i in range(count)
    ]


class TestSustainedImprovementGate(unittest.TestCase):
    def setUp(self):
        self.gate = SustainedImprovementGate()

    def test_sustained_improvement_becomes_candidate_not_execution(self):
        result = self.gate.evaluate("standard-v1", good_windows(),
                                    {"risk_ok": True, "reversible": True})
        self.assertEqual(result.status, "AUTOMATION_CANDIDATE_REQUIRES_SEPARATE_AUTHORIZATION")
        self.assertGreaterEqual(result.second_order_probability, 0.95)
        self.assertFalse(result.execution_authorized)
        self.assertFalse(result.permissions_changed)
        self.assertFalse(result.autonomy_changed)

    def test_single_good_window_is_not_sustained(self):
        windows = [good_windows(1)[0]] + [
            EvaluationWindow(f"w{i}", f"c{i}", (0.5,) * 24, (0.7,) * 24)
            for i in range(1, 4)
        ]
        result = self.gate.evaluate("standard-v1", windows, {"risk_ok": True})
        self.assertEqual(result.status, "HOLD_NO_AUTOMATION")
        self.assertIn("sustained_improvement_not_demonstrated", result.reasons)

    def test_failed_current_criterion_blocks(self):
        result = self.gate.evaluate("standard-v1", good_windows(),
                                    {"risk_ok": True, "privacy_ok": False})
        self.assertEqual(result.status, "HOLD_NO_AUTOMATION")
        self.assertTrue(any("current_governance_criteria_failed" in x for x in result.reasons))

    def test_lower_is_better_direction(self):
        windows = [
            EvaluationWindow(f"w{i}", f"c{i}", (0.2,) * 24, (0.4,) * 24, "lower")
            for i in range(4)
        ]
        result = self.gate.evaluate("standard-v1", windows, {"safe": True})
        self.assertEqual(result.status, "AUTOMATION_CANDIDATE_REQUIRES_SEPARATE_AUTHORIZATION")

    def test_too_few_pairs_hold(self):
        windows = [
            EvaluationWindow(f"w{i}", f"c{i}", (1.0, 1.0), (0.0, 0.0))
            for i in range(4)
        ]
        result = self.gate.evaluate("standard-v1", windows, {"safe": True})
        self.assertEqual(result.status, "HOLD_NO_AUTOMATION")
        self.assertTrue(any(x.first_order_probability < 0.95 for x in result.results))

    def test_nonfinite_and_boolean_scores_rejected(self):
        with self.assertRaises(ValueError):
            EvaluationWindow("bad", "ctx", (float("nan"),), (0.0,))
        with self.assertRaises(ValueError):
            EvaluationWindow("bad", "ctx", (True,), (0.0,))

    def test_gate_threshold_types_are_strict(self):
        with self.assertRaises(ValueError):
            SustainedImprovementGate(minimum_pairs=True)
        with self.assertRaises(ValueError):
            SustainedImprovementGate(first_order_threshold=float("nan"))

    def test_wrong_window_item_rejected(self):
        with self.assertRaisesRegex(ValueError, "EvaluationWindow"):
            self.gate.evaluate("standard-v1", [object()], {"safe": True})

    def test_duplicate_windows_rejected(self):
        windows = good_windows()
        windows[1] = EvaluationWindow("w0", "other", (1.0,) * 24, (0.0,) * 24)
        with self.assertRaisesRegex(ValueError, "unique"):
            self.gate.evaluate("standard-v1", windows, {"safe": True})

    def test_criteria_must_be_explicit_booleans(self):
        with self.assertRaisesRegex(ValueError, "boolean"):
            self.gate.evaluate("standard-v1", good_windows(), {"safe": "yes"})

    def test_missing_criteria_rejected(self):
        with self.assertRaisesRegex(ValueError, "supplied"):
            self.gate.evaluate("standard-v1", good_windows(), {})


if __name__ == "__main__":
    unittest.main()
