import unittest
from datetime import datetime, timezone

from ceunia.environment_observer import (
    EnvironmentSignals,
    ObserverPolicy,
    observe_environment,
)


class EnvironmentObserverTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)

    def signals(self, **overrides):
        values = {
            "observed_at": self.now,
            "latency_ms": 120.0,
            "available": True,
            "error_count": 0,
            "connection_lost": False,
        }
        values.update(overrides)
        return EnvironmentSignals(**values)

    def test_normal_snapshot_does_not_execute_or_expand_permissions(self):
        result = observe_environment(self.signals())
        self.assertEqual(result["status"], "NORMAL")
        self.assertEqual(result["recommendation"], "CONTINUE_WITHIN_EXISTING_PERMISSION")
        self.assertEqual(result["execution"], "NOT_EXECUTED")
        self.assertEqual(result["permission_change"], "NONE")
        self.assertFalse(result["personal_data_collected"])
        self.assertEqual(len(result["content_sha256"]), 64)

    def test_warning_requests_pause_and_human_review(self):
        result = observe_environment(self.signals(latency_ms=1600))
        self.assertEqual(result["status"], "DEGRADED")
        self.assertEqual(result["recommendation"], "PAUSE_AND_REQUEST_HUMAN_REVIEW")

    def test_critical_signal_requests_stop(self):
        result = observe_environment(self.signals(connection_lost=True))
        self.assertEqual(result["status"], "CRITICAL")
        self.assertEqual(result["recommendation"], "STOP_AND_REQUEST_HUMAN_REVIEW")

    def test_unavailable_and_repeated_errors_are_critical(self):
        result = observe_environment(self.signals(available=False, error_count=3))
        self.assertEqual(result["status"], "CRITICAL")
        self.assertIn("environment_unavailable", result["critical_conditions"])
        self.assertIn("errors_at_or_above_stop_threshold", result["critical_conditions"])

    def test_custom_policy_is_applied_and_recorded(self):
        policy = ObserverPolicy(latency_warning_ms=100, latency_stop_ms=200,
                                errors_warning=2, errors_stop=4)
        result = observe_environment(self.signals(latency_ms=150), policy=policy)
        self.assertEqual(result["status"], "DEGRADED")
        self.assertEqual(result["policy"]["latency_warning_ms"], 100)

    def test_rejects_naive_timestamp(self):
        with self.assertRaisesRegex(ValueError, "timezone_aware"):
            self.signals(observed_at=datetime(2026, 12, 1, 12, 0))

    def test_rejects_invalid_telemetry(self):
        with self.assertRaises(ValueError):
            self.signals(latency_ms=float("nan"))
        with self.assertRaises(ValueError):
            self.signals(error_count=True)
        with self.assertRaises(ValueError):
            self.signals(available=1)

    def test_rejects_policy_with_inverted_thresholds(self):
        with self.assertRaisesRegex(ValueError, "must_not_exceed"):
            ObserverPolicy(latency_warning_ms=300, latency_stop_ms=200)

    def test_rejects_unapproved_signal_source(self):
        with self.assertRaisesRegex(ValueError, "unsupported_signal_source"):
            self.signals(source="screen_capture")

    def test_hash_is_deterministic_for_same_observation(self):
        first = observe_environment(self.signals())
        second = observe_environment(self.signals())
        self.assertEqual(first["content_sha256"], second["content_sha256"])


if __name__ == "__main__":
    unittest.main()
