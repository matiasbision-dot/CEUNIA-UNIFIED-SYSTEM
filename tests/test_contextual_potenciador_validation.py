import csv
import tempfile
import unittest
from pathlib import Path

from experiments.CEUNIA_CONTEXTUAL_POTENCIADOR_VALIDATION_OMEGA3 import (
    bootstrap_mean_ci, evaluate, load_rows,
)


class ContextualPotenciadorValidationTests(unittest.TestCase):
    def _csv(self, rows):
        handle = tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8", suffix=".csv", delete=False)
        writer = csv.DictWriter(handle, fieldnames=[
            "seed", "context", "candidate", "sample_count", "baseline_loss",
            "candidate_loss", "incremental_cost", "risk", "inertia", "evidence_ref",
        ])
        writer.writeheader()
        writer.writerows(rows)
        handle.close()
        self.addCleanup(Path(handle.name).unlink, missing_ok=True)
        return handle.name

    def test_paired_multiseed_summary_and_selector_replay(self):
        rows = []
        for seed in ("s1", "s2", "s3", "s4"):
            rows.extend([
                {"seed": seed, "context": "delayed", "candidate": "potercia",
                 "sample_count": 500, "baseline_loss": 0.5, "candidate_loss": 0.45,
                 "incremental_cost": 0.05, "risk": 0.05, "inertia": 0.1,
                 "evidence_ref": f"run-{seed}-p"},
                {"seed": seed, "context": "delayed", "candidate": "expensive",
                 "sample_count": 500, "baseline_loss": 0.5, "candidate_loss": 0.4,
                 "incremental_cost": 0.8, "risk": 0.05, "inertia": 0.1,
                 "evidence_ref": f"run-{seed}-x"},
            ])
        report = evaluate(load_rows(self._csv(rows)), iterations=500)
        result = report["contexts"]["delayed"]["candidate_results"]["potercia"]
        self.assertEqual(result["seed_count"], 4)
        self.assertAlmostEqual(result["mean_relative_oos_gain"], 0.1)
        self.assertEqual(result["selector_recommendation_rate"], 1.0)
        self.assertEqual(report["synthetic_data_generated"], False)

    def test_duplicate_seed_context_candidate_is_rejected(self):
        row = {"seed": "s1", "context": "c", "candidate": "p",
               "sample_count": 100, "baseline_loss": 0.5, "candidate_loss": 0.4,
               "incremental_cost": 0.0, "risk": 0.0, "inertia": 0.0,
               "evidence_ref": "run-1"}
        with self.assertRaisesRegex(ValueError, "duplicate_seed_context_candidate"):
            load_rows(self._csv([row, row]))

    def test_bootstrap_is_reproducible(self):
        first = bootstrap_mean_ci([0.01, 0.02, 0.03, 0.04], iterations=500, seed=7)
        second = bootstrap_mean_ci([0.01, 0.02, 0.03, 0.04], iterations=500, seed=7)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
