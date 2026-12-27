import unittest
from datetime import datetime, timedelta, timezone

from ceunia.forecast_audit import ForecastAudit


class ForecastAuditTests(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        self.audit = ForecastAudit(history_limit=3)

    def issue(self, forecast_id, minute, predicted, baseline):
        return self.audit.issue(
            forecast_id, issued_at=self.start + timedelta(minutes=minute),
            predicted_value=predicted, baseline_predicted_value=baseline,
        )

    def settle(self, forecast_id, minute, observed):
        return self.audit.settle(
            forecast_id, observed_at=self.start + timedelta(minutes=minute),
            observed_value=observed,
        )

    def test_outcome_must_be_observed_after_issue(self):
        self.issue("f1", 0, 100, 90)
        with self.assertRaisesRegex(ValueError, "outcome_must_follow"):
            self.settle("f1", 0, 110)

    def test_prequential_metrics_and_baseline_comparison(self):
        self.issue("f1", 0, 100, 80)
        self.settle("f1", 1, 110)
        self.issue("f2", 2, 200, 180)
        self.settle("f2", 3, 210)
        metrics = self.audit.metrics()
        self.assertEqual(metrics["n_settled"], 2)
        self.assertEqual(metrics["mae"], 10)
        self.assertEqual(metrics["baseline_mae"], 30)
        self.assertAlmostEqual(metrics["skill_vs_baseline"], 2 / 3)
        self.assertEqual(metrics["status"], "DESCRIPTIVE_ONLY_NOT_VALIDATION")

    def test_pending_forecast_is_not_scored(self):
        self.issue("f1", 0, 100, 90)
        metrics = self.audit.metrics()
        self.assertEqual(metrics["n_settled"], 0)
        self.assertEqual(metrics["n_pending"], 1)
        self.assertIsNone(metrics["mae"])

    def test_rejects_duplicate_id_and_double_settlement(self):
        self.issue("f1", 0, 100, 90)
        with self.assertRaisesRegex(ValueError, "unique"):
            self.issue("f1", 1, 100, 90)
        self.settle("f1", 2, 105)
        with self.assertRaisesRegex(ValueError, "unknown_or_already"):
            self.settle("f1", 3, 105)

    def test_rejects_out_of_order_issue_and_settlement(self):
        self.issue("f1", 0, 100, 90)
        self.issue("f2", 1, 100, 90)
        with self.assertRaisesRegex(ValueError, "issue_times"):
            self.issue("f3", 0, 100, 90)
        self.settle("f2", 3, 110)
        with self.assertRaisesRegex(ValueError, "settlement_times"):
            self.settle("f1", 2, 110)

    def test_settled_history_is_bounded(self):
        for i in range(4):
            self.issue(f"f{i}", i * 2, 100, 90)
            self.settle(f"f{i}", i * 2 + 1, 110)
        metrics = self.audit.metrics()
        self.assertEqual(metrics["n_settled"], 3)
        self.assertEqual(metrics["history_limit"], 3)

    def test_forecast_id_cannot_be_reused_after_bounded_history_eviction(self):
        for i in range(4):
            self.issue(f"f{i}", i * 2, 100, 90)
            self.settle(f"f{i}", i * 2 + 1, 110)
        with self.assertRaisesRegex(ValueError, "unique"):
            self.issue("f0", 10, 100, 90)

    def test_rejects_invalid_values_and_naive_times(self):
        with self.assertRaises(ValueError):
            self.audit.issue("f1", issued_at=self.start, predicted_value=float("nan"), baseline_predicted_value=0)
        with self.assertRaisesRegex(ValueError, "timezone_aware"):
            self.audit.issue("f1", issued_at=datetime(2026, 12, 1), predicted_value=1, baseline_predicted_value=1)

    def test_zero_baseline_error_has_undefined_skill(self):
        self.issue("f1", 0, 10, 10)
        self.settle("f1", 1, 10)
        self.assertIsNone(self.audit.metrics()["skill_vs_baseline"])


if __name__ == "__main__":
    unittest.main()
