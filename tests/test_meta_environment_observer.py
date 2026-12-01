import unittest
from datetime import datetime, timedelta, timezone

from ceunia.environment_observer import EnvironmentSignals
from ceunia.meta_environment_observer import MetaMAA, MetaMAAPolicy


class MetaMAATests(unittest.TestCase):
    def make_signal(self, minute, latency=100.0, errors=0, available=True, lost=False):
        return EnvironmentSignals(
            observed_at=datetime(2026, 12, 1, tzinfo=timezone.utc) + timedelta(minutes=minute),
            latency_ms=latency, available=available, error_count=errors,
            connection_lost=lost,
        )

    def test_bounded_history_and_rolling_median_forecast(self):
        observer = MetaMAA(policy=MetaMAAPolicy(history_limit=3, forecast_window=2, persistence_count=2))
        for minute, latency in enumerate((100, 200, 300, 400)):
            result = observer.observe(self.make_signal(minute, latency=latency))
        self.assertEqual(observer.history_size, 3)
        self.assertEqual(result["history_size"], 3)
        self.assertEqual(result["latency_forecast"]["method"], "rolling_median")
        self.assertEqual(result["latency_forecast"]["next_latency_ms_point"], 350)

    def test_persistent_degradation_requests_review(self):
        observer = MetaMAA(policy=MetaMAAPolicy(history_limit=5, forecast_window=3, persistence_count=3))
        observer.observe(self.make_signal(0))
        observer.observe(self.make_signal(1, latency=1600))
        observer.observe(self.make_signal(2, latency=1700))
        result = observer.observe(self.make_signal(3, latency=1800))
        self.assertTrue(result["persistent_degradation_detected"])
        self.assertEqual(result["recommendation"], "PAUSE_AND_REQUEST_HUMAN_REVIEW")

    def test_normal_observation_resets_consecutive_degradation(self):
        observer = MetaMAA(policy=MetaMAAPolicy(history_limit=5, forecast_window=3, persistence_count=2))
        observer.observe(self.make_signal(0, latency=1600))
        observer.observe(self.make_signal(1, latency=1600))
        result = observer.observe(self.make_signal(2, latency=100))
        self.assertFalse(result["persistent_degradation_detected"])
        self.assertEqual(result["consecutive_degraded_or_critical"], 0)

    def test_rejects_non_chronological_observations(self):
        observer = MetaMAA()
        observer.observe(self.make_signal(2))
        with self.assertRaisesRegex(ValueError, "strictly_chronological"):
            observer.observe(self.make_signal(2))

    def test_forecast_scoring_is_transparent(self):
        result = MetaMAA().evaluate_forecast(100, 125)
        self.assertEqual(result["absolute_error_ms"], 25)
        self.assertEqual(result["signed_error_ms"], 25)

    def test_forecast_scoring_rejects_invalid_values(self):
        with self.assertRaises(ValueError):
            MetaMAA().evaluate_forecast(float("nan"), 10)

    def test_no_execution_or_permission_or_autonomy_change(self):
        result = MetaMAA().observe(self.make_signal(0))
        self.assertEqual(result["execution"], "NOT_EXECUTED")
        self.assertEqual(result["permission_change"], "NONE")
        self.assertEqual(result["autonomy_change"], "NONE")
        self.assertFalse(result["personal_data_collected"])
        self.assertEqual(len(result["content_sha256"]), 64)

    def test_policy_validation(self):
        with self.assertRaises(ValueError):
            MetaMAAPolicy(history_limit=2, forecast_window=3)


if __name__ == "__main__":
    unittest.main()
