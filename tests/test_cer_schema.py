import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas" / "cer-event-v1.schema.json").read_text(encoding="utf-8"))

VALID = {
    "event_id": "cer-schema-test-001",
    "schema_version": "1.0.0",
    "timestamp": "2026-12-20T12:00:00Z",
    "event_type": "benchmark_result",
    "subject": {"subject_id": "model-a", "kind": "model", "version": "1.2"},
    "profile": "VES-B",
    "status": "TESTED",
    "evidence": {"claim": "Observed benchmark result", "method": "Fixed protocol and holdout"}
}

class CERSchemaTests(unittest.TestCase):
    def setUp(self):
        Draft202012Validator.check_schema(SCHEMA)
        self.validator = Draft202012Validator(SCHEMA, format_checker=FormatChecker())

    def test_accepts_valid_event(self):
        self.assertEqual(list(self.validator.iter_errors(VALID)), [])

    def test_rejects_unknown_top_level_field(self):
        event = {**VALID, "unregistered_field": True}
        self.assertTrue(list(self.validator.iter_errors(event)))

    def test_rejects_timestamp_without_timezone(self):
        event = {**VALID, "timestamp": "2026-12-20T12:00:00"}
        self.assertTrue(list(self.validator.iter_errors(event)))

    def test_rejects_malformed_hash(self):
        event = {**VALID, "integrity": {"event_sha256": "not-a-hash"}}
        self.assertTrue(list(self.validator.iter_errors(event)))

if __name__ == "__main__":
    unittest.main()
