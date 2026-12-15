import unittest
from ceunia.drift_decision_gate import DriftDecisionGate, DriftDecisionPolicy


class DriftDecisionGateTests(unittest.TestCase):
    def setUp(self):
        self.gate = DriftDecisionGate(policy=DriftDecisionPolicy(confirmation_count=2, uncertainty_fraction=.8))

    def signal(self, detected, absolute=0, relative=0):
        return {"drift_detected": detected, "absolute_increase": absolute, "relative_increase": relative}

    def test_single_positive_waits_without_action(self):
        result = self.gate.evaluate(self.signal(True, 12, .6), absolute_threshold=10, relative_threshold=.5)
        self.assertEqual(result["state"], "PENDING_CONFIRMATION")
        self.assertEqual(result["execution"], "NOT_EXECUTED")

    def test_two_consecutive_positives_request_human_review(self):
        self.gate.evaluate(self.signal(True, 12, .6), absolute_threshold=10, relative_threshold=.5)
        result = self.gate.evaluate(self.signal(True, 13, .7), absolute_threshold=10, relative_threshold=.5)
        self.assertEqual(result["state"], "CONFIRMED_SIGNAL_REQUIRES_HUMAN_REVIEW")
        self.assertEqual(result["recommendation"], "PAUSE_AND_REQUEST_HUMAN_REVIEW")

    def test_negative_signal_resets_confirmation(self):
        self.gate.evaluate(self.signal(True, 12, .6), absolute_threshold=10, relative_threshold=.5)
        result = self.gate.evaluate(self.signal(False, 0, 0), absolute_threshold=10, relative_threshold=.5)
        self.assertEqual(result["consecutive_positive_signals"], 0)
        self.assertEqual(result["state"], "NO_ACTIONABLE_SIGNAL")

    def test_near_threshold_is_uncertain_hold(self):
        result = self.gate.evaluate(self.signal(False, 8.5, .2), absolute_threshold=10, relative_threshold=.5)
        self.assertEqual(result["state"], "UNCERTAIN_HOLD")
        self.assertEqual(result["recommendation"], "HOLD_AND_GATHER_MORE_OBSERVATIONS")

    def test_no_signal_continues_monitoring(self):
        result = self.gate.evaluate(self.signal(False, 2, .05), absolute_threshold=10, relative_threshold=.5)
        self.assertEqual(result["state"], "NO_ACTIONABLE_SIGNAL")

    def test_rejects_malformed_signal(self):
        with self.assertRaisesRegex(ValueError, "boolean"):
            self.gate.evaluate({}, absolute_threshold=10, relative_threshold=.5)

    def test_rejects_invalid_policy(self):
        with self.assertRaises(ValueError):
            DriftDecisionPolicy(confirmation_count=0)


if __name__ == "__main__":
    unittest.main()
