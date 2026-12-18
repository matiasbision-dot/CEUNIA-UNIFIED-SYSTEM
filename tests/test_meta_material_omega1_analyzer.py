"""Regression tests for the ZEUNIA Ω1 CSV analyzer."""
import csv
import tempfile
import unittest
from pathlib import Path

from experiments.meta_material_omega1.analyze_sensor_csv import analyze


FIELDS = ["timestamp_utc", "sample_id", "cycle", "phase", "strain", "resistance_ohm", "temperature_c"]


class AnalyzerTests(unittest.TestCase):
    def write_csv(self, rows):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "sample.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return path

    def row(self, timestamp, phase, resistance, cycle="1"):
        return {"timestamp_utc": timestamp, "sample_id": "S1", "cycle": cycle,
                "phase": phase, "strain": "0.0", "resistance_ohm": str(resistance),
                "temperature_c": "23.0"}

    def test_valid_utc_and_explicit_baseline(self):
        path = self.write_csv([
            self.row("2026-12-18T10:00:00Z", "baseline", 100),
            self.row("2026-12-18T10:01:00Z", "loading", 110),
        ])
        result = analyze(path)
        sample = result["samples"]["S1"]
        self.assertEqual(result["schema"], "ZEUNIA_META_MATERIAL_OMEGA1_ANALYSIS_V0_2")
        self.assertEqual(sample["baseline_ohm"], 100)
        self.assertEqual(sample["baseline_observations"], 1)
        self.assertAlmostEqual(sample["relative_change_max"], 0.1)

    def test_rejects_timestamp_without_timezone(self):
        path = self.write_csv([self.row("2026-12-18T10:00:00", "baseline", 100)])
        with self.assertRaisesRegex(ValueError, "must include a timezone"):
            analyze(path)

    def test_rejects_non_utc_timestamp(self):
        path = self.write_csv([self.row("2026-12-18T10:00:00+03:00", "baseline", 100)])
        with self.assertRaisesRegex(ValueError, "must be UTC"):
            analyze(path)

    def test_rejects_missing_baseline(self):
        path = self.write_csv([self.row("2026-12-18T10:00:00Z", "loading", 100)])
        with self.assertRaisesRegex(ValueError, "explicit baseline/rest"):
            analyze(path)

    def test_rejects_negative_cycle(self):
        path = self.write_csv([self.row("2026-12-18T10:00:00Z", "baseline", 100, "-1")])
        with self.assertRaisesRegex(ValueError, "cycle must be >= 0"):
            analyze(path)


if __name__ == "__main__":
    unittest.main()
