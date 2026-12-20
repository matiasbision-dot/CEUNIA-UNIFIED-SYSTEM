import unittest
from scripts.validate_cer import validate

VALID = {
    "event_id": "cer-test-001",
    "schema_version": "1.0.0",
    "timestamp": "2026-12-20T12:00:00Z",
    "event_type": "benchmark_result",
    "subject": {"subject_id": "model-a", "kind": "model", "version": "1.2"},
    "profile": "VES-B",
    "status": "TESTED",
    "evidence": {"claim": "Observed benchmark result", "method": "Fixed protocol and holdout"}
}

class CERValidatorTests(unittest.TestCase):
    def test_accepts_minimum_valid_event(self):
        self.assertEqual(validate(VALID), [])

    def test_rejects_missing_required_field(self):
        event = dict(VALID)
        del event["evidence"]
        self.assertTrue(any("missing required field: evidence" in e for e in validate(event)))

    def test_rejects_unknown_profile(self):
        event = {**VALID, "profile": "VES-X"}
        self.assertTrue(any("profile must be one of" in e for e in validate(event)))

    def test_rejects_invalid_timestamp(self):
        event = {**VALID, "timestamp": "yesterday"}
        self.assertTrue(any("ISO-8601" in e for e in validate(event)))

    def test_rejects_timestamp_without_timezone(self):
        event = {**VALID, "timestamp": "2026-12-20T12:00:00"}
        self.assertTrue(any("explicit UTC offset" in e for e in validate(event)))

    def test_rejects_non_numeric_metric(self):
        event = {**VALID, "evidence": {**VALID["evidence"], "metrics": [
            {"name": "accuracy", "value": "high", "direction": "higher_is_better"}
        ]}}
        self.assertTrue(any("must be numeric" in e for e in validate(event)))

if __name__ == "__main__":
    unittest.main()
