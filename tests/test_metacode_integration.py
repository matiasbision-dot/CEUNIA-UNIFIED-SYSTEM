"""Tests for MetaCode CER persistence and runtime integration."""
import json
import os
import tempfile
import unittest
from core.runtime import CEUNIAEngine
from ceunia.metacode.integration import consolidate_evidence

class MetaCodeIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.output_dir = os.path.join(self.temp.name, "cer")
        self.runtime = CEUNIAEngine(os.path.join(self.temp.name, "runtime.sqlite3"))
        self.report = {
            "experiment_id": "INTEGRATION-SMOKE-01",
            "domain": "software_quality",
            "baseline_mae": 1.0,
            "model_mae": 0.9,
            "test_n": 20,
            "source": "synthetic test fixture",
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_persists_content_addressed_cer_and_runtime_snapshot(self):
        result = consolidate_evidence([self.report], self.output_dir,
            code_version="test-commit", environment="python-unittest",
            runtime=self.runtime)
        self.assertEqual(result["experiment_count"], 1)
        self.assertEqual(result["evidence_status"],
            "STRUCTURE_VALIDATED_SOURCE_TRUTH_NOT_ESTABLISHED")
        self.assertEqual(result["runtime_snapshot"]["health"]["status"], "READY")
        self.assertFalse(result["runtime_snapshot"]["metrics"]["raw_task_text_persisted"])
        with open(result["artifact_path"], encoding="utf-8") as handle:
            artifact = json.load(handle)
        self.assertEqual(artifact["bundle_sha256"], result["bundle_sha256"])
        self.assertEqual(artifact["decisions"][0]["evidence_grade"],
            "REPORTED_RESULT_NOT_INDEPENDENTLY_REPRODUCED")

    def test_repeated_consolidation_preserves_original_artifact(self):
        first = consolidate_evidence([self.report], self.output_dir,
            code_version="same", environment="test")
        with open(first["artifact_path"], encoding="utf-8") as handle:
            original = handle.read()
        second = consolidate_evidence([self.report], self.output_dir,
            code_version="same", environment="test")
        with open(second["artifact_path"], encoding="utf-8") as handle:
            self.assertEqual(handle.read(), original)
        self.assertEqual(first["bundle_sha256"], second["bundle_sha256"])

    def test_rejects_incompatible_runtime(self):
        with self.assertRaises(TypeError):
            consolidate_evidence([self.report], self.output_dir, runtime=object())

    def test_invalid_report_does_not_create_artifact(self):
        invalid = dict(self.report, baseline_mae=float("nan"))
        with self.assertRaises(ValueError):
            consolidate_evidence([invalid], self.output_dir)
        self.assertFalse(os.path.exists(self.output_dir) and os.listdir(self.output_dir))

if __name__ == "__main__":
    unittest.main()
