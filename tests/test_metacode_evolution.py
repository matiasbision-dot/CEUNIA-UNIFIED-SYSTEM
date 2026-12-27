import unittest
from ceunia.metacode.evolution import evaluate_experiment, build_cer_bundle


class MetaCodeEvolutionTests(unittest.TestCase):
    def base_report(self, **overrides):
        report = {
            "experiment_id": "NASA-POWER-2026-10",
            "domain": "environmental_prediction",
            "baseline_mae": 1.291156186612576,
            "model_mae": 1.1924114948962365,
            "walkforward_mae": 1.1846364064690789,
            "test_n": 493,
            "configurations_passed": 99,
            "configurations_total": 99,
            "source": "NASA POWER, operator-reported",
            "period": ["2020-01-01", "2026-10-14"],
            "source_hashes": [],
        }
        report.update(overrides)
        return report

    def test_nasa_reported_metrics_remain_reported(self):
        result = evaluate_experiment(self.base_report())
        self.assertEqual(result.status, "REPORTED_IMPROVEMENT_PENDING_REPRODUCTION")
        self.assertAlmostEqual(result.metrics["model_mae_improvement_pct"], 7.647773, places=5)
        self.assertEqual(result.metrics["test_n"], 493)

    def test_reproduced_flag_and_hash_do_not_upgrade_evidence(self):
        result = evaluate_experiment(self.base_report(reproduced=True, source_hashes=["a" * 64]))
        self.assertEqual(result.evidence_grade, "REPORTED_RESULT_NOT_INDEPENDENTLY_REPRODUCED")

    def test_reproduction_metadata_requires_audit(self):
        result = evaluate_experiment(self.base_report(reproduction={
            "protocol_id": "protocol-v1", "independent_reviewer": "reviewer-01",
            "run_id": "run-001",
            "artifacts": [{"path": "results.json", "sha256": "a" * 64}],
        }))
        self.assertEqual(result.point_albedrio, "INDEPENDENT_REPRODUCTION_AUDIT")

    def test_no_improvement_holds(self):
        result = evaluate_experiment(self.base_report(model_mae=1.30))
        self.assertEqual(result.point_albedrio, "HOLD_AND_REVIEW")

    def test_negative_and_placebo_like_result_is_preserved(self):
        result = evaluate_experiment(self.base_report(model_mae=1.30, notes=["negative control"]))
        self.assertEqual(result.status, "NO_IMPROVEMENT")
        self.assertIn("negative control", self.base_report(model_mae=1.30, notes=["negative control"])["notes"])

    def test_boolean_sample_size_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_experiment(self.base_report(test_n=True))

    def test_nan_and_infinity_rejected(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                evaluate_experiment(self.base_report(model_mae=value))

    def test_configuration_counts_must_be_coherent(self):
        with self.assertRaises(ValueError):
            evaluate_experiment(self.base_report(configurations_passed=100))
        with self.assertRaises(ValueError):
            evaluate_experiment(self.base_report(configurations_passed=99, configurations_total=None))

    def test_missing_finance_metrics_are_not_fabricated(self):
        with self.assertRaises(ValueError):
            evaluate_experiment({
                "experiment_id": "FINANCE-PENDING", "domain": "finance",
                "baseline_mae": None, "model_mae": None,
            })

    def test_missing_or_non_text_identity_rejected(self):
        for field, value in (("experiment_id", None), ("domain", None), ("experiment_id", 42)):
            report = self.base_report(**{field: value})
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                evaluate_experiment(report)

    def test_duplicate_source_hashes_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicados"):
            evaluate_experiment(self.base_report(source_hashes=["a" * 64, "a" * 64]))

    def test_notes_must_be_text_list(self):
        with self.assertRaisesRegex(ValueError, "notes"):
            evaluate_experiment(self.base_report(notes="not a list"))

    def test_bundle_rejects_non_json_metadata(self):
        report = self.base_report(period={"start": object()})
        with self.assertRaises(TypeError):
            build_cer_bundle([report])

    def test_invalid_hash_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_experiment(self.base_report(source_hashes=["not-a-hash"]))

    def test_bundle_hash_is_stable_and_excludes_timestamp(self):
        report = self.base_report()
        first = build_cer_bundle([report], code_version="abc", environment="python-3.12")
        second = build_cer_bundle([report], code_version="abc", environment="python-3.12")
        self.assertEqual(first["bundle_sha256"], second["bundle_sha256"])
        self.assertNotEqual(first["created_at_utc"], None)

    def test_duplicate_experiment_ids_rejected(self):
        with self.assertRaises(ValueError):
            build_cer_bundle([self.base_report(), self.base_report()])

    def test_empty_bundle_allowed(self):
        bundle = build_cer_bundle([])
        self.assertEqual(bundle["experiment_count"], 0)
        self.assertEqual(len(bundle["bundle_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
