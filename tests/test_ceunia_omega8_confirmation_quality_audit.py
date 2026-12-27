import unittest

from experiments.ceunia_omega8_confirmation_quality_audit import build_report


class Omega8ConfirmationAuditTests(unittest.TestCase):
    def test_report_is_deterministic_and_covers_all_scenarios_and_policies(self):
        first = build_report()
        second = build_report()
        self.assertEqual(first, second)
        self.assertEqual(first["seed_count"], 20)
        self.assertEqual(first["samples_per_scenario"], 60)
        self.assertEqual(len(first["results"]), 15)
        self.assertEqual(
            {row["scenario"] for row in first["results"]},
            {"stable", "single_spike", "persistent_drift", "transient_drift", "recovery"},
        )
        self.assertEqual(
            {row["policy"] for row in first["results"]},
            {"naive_consecutive", "time_separated", "nonoverlap_windows"},
        )

    def test_rates_are_bounded_and_no_production_claim_is_made(self):
        report = build_report()
        for row in report["results"]:
            self.assertGreaterEqual(row["confirmation_rate"], 0)
            self.assertLessEqual(row["confirmation_rate"], 1)
            self.assertGreaterEqual(row["false_confirmation_rate"], 0)
            self.assertLessEqual(row["false_confirmation_rate"], 1)
        self.assertIn("synthetic only", report["limitations"])
        self.assertIn("not calibrated to real data", report["limitations"])


if __name__ == "__main__":
    unittest.main()
