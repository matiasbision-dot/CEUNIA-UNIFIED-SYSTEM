import unittest
from datetime import datetime, timedelta, timezone

from ceunia.drift_monitor import DriftPolicy, ForecastDriftMonitor
from ceunia.drift_decision_gate import DriftDecisionGate, DriftDecisionPolicy
from ceunia.drift_monitor_gate_adapter import DriftMonitorGateAdapter


class DriftMonitorGateIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.policy = DriftPolicy(window_size=3, min_relative_increase=.5, min_absolute_increase=10)
        self.monitor = ForecastDriftMonitor(policy=self.policy)
        self.adapter = DriftMonitorGateAdapter(
            gate=DriftDecisionGate(policy=DriftDecisionPolicy(confirmation_count=2, uncertainty_fraction=.8)),
            policy=self.policy,
        )
        self.start = datetime(2026, 12, 1, tzinfo=timezone.utc)

    def add(self, i, error):
        return self.monitor.add_settled({
            "forecast_id": f"synthetic-{i}",
            "observed_at": (self.start + timedelta(minutes=i)).isoformat(),
            "absolute_error": error,
            "baseline_absolute_error": error + 1,
        })

    def test_insufficient_history_passes_without_action(self):
        result = None
        for i in range(5):
            result = self.add(i, 10)
        gated = self.adapter.evaluate(result)
        self.assertEqual(gated["state"], "NO_ACTIONABLE_SIGNAL")
        self.assertEqual(gated["execution"], "NOT_EXECUTED")

    def test_persistent_drift_requires_review_after_confirmation(self):
        for i in range(3):
            self.add(i, 10)
        self.add(3, 30)
        self.add(4, 35)
        first = self.add(5, 40)
        second = self.add(6, 45)
        self.assertTrue(first["drift_detected"])
        one = self.adapter.evaluate(first)
        two = self.adapter.evaluate(second)
        self.assertEqual(one["state"], "PENDING_CONFIRMATION")
        self.assertEqual(two["state"], "CONFIRMED_SIGNAL_REQUIRES_HUMAN_REVIEW")
        self.assertEqual(two["recommendation"], "PAUSE_AND_REQUEST_HUMAN_REVIEW")
        self.assertEqual(two["execution"], "NOT_EXECUTED")
        self.assertFalse(two["model_updated"])

    def test_negative_monitor_signal_resets_confirmation(self):
        positive = {"status": "POTENTIAL_DRIFT_REQUIRES_HUMAN_REVIEW",
            "drift_detected": True, "absolute_increase": 20, "relative_increase": .7}
        negative = {"status": "NO_DRIFT_THRESHOLD_CROSSED",
            "drift_detected": False, "absolute_increase": 0, "relative_increase": 0}
        self.adapter.evaluate(positive)
        result = self.adapter.evaluate(negative)
        self.assertEqual(result["consecutive_positive_signals"], 0)
        self.assertEqual(result["state"], "NO_ACTIONABLE_SIGNAL")

    def test_single_spike_can_confirm_due_to_overlapping_windows(self):
        for i in range(5):
            self.add(i, 10)
        spike = self.add(5, 80)
        self.assertTrue(spike["drift_detected"])
        pending = self.adapter.evaluate(spike)
        self.assertEqual(pending["state"], "PENDING_CONFIRMATION")
        # The same spike remains in the next rolling window, creating a second
        # positive signal despite no new spike. This is a known false-confirmation risk.
        next_window = self.add(6, 10)
        self.assertTrue(next_window["drift_detected"])
        confirmed = self.adapter.evaluate(next_window)
        self.assertEqual(confirmed["state"], "CONFIRMED_SIGNAL_REQUIRES_HUMAN_REVIEW")
        self.assertEqual(confirmed["recommendation"], "PAUSE_AND_REQUEST_HUMAN_REVIEW")

    def test_adapter_rejects_malformed_monitor_output(self):
        with self.assertRaisesRegex(ValueError, "boolean"):
            self.adapter.evaluate({"status": "NO_DATA"})

if __name__ == "__main__":
    unittest.main()
