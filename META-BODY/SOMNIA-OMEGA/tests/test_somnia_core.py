import json
import unittest
from pathlib import Path

from somnia_core import validate_event, propose_environment_action


class SomniaCoreTests(unittest.TestCase):
    def setUp(self):
        self.event = {
            "event_id": "SYN-0001",
            "timestamp": "2026-12-14T00:00:00Z",
            "source": "synthetic_fixture",
            "event_type": "OBSERVATION",
            "data_status": "synthetic",
            "consent_scope": "local_only",
            "schema_version": "0.1",
            "quality": "high",
            "metric": "room_temperature",
            "value": 19.5,
            "unit": "C"
        }

    def test_valid_synthetic_event(self):
        validate_event(self.event)

    def test_missing_data_is_not_zero(self):
        event = dict(self.event)
        event.pop("value")
        validate_event(event)
        self.assertNotIn("value", event)

    def test_invalid_quality_rejected(self):
        event = dict(self.event, quality="invalid")
        with self.assertRaises(ValueError):
            validate_event(event)

    def test_unsupported_event_type_rejected(self):
        event = dict(self.event, event_type="DIAGNOSIS")
        with self.assertRaises(ValueError):
            validate_event(event)

    def test_low_quality_abstains(self):
        self.assertEqual(
            propose_environment_action(
                signal_quality="low", consented=True,
                requested_action="LIGHT_ADJUST",
                within_user_bounds=True, device_available=True
            ),
            "ABSTAIN"
        )

    def test_missing_consent_requests_permission(self):
        self.assertEqual(
            propose_environment_action(
                signal_quality="high", consented=False,
                requested_action="LIGHT_ADJUST",
                within_user_bounds=True, device_available=True
            ),
            "ASK_PERMISSION"
        )

    def test_unbounded_action_abstains(self):
        self.assertEqual(
            propose_environment_action(
                signal_quality="high", consented=True,
                requested_action="LIGHT_ADJUST",
                within_user_bounds=False, device_available=True
            ),
            "ABSTAIN"
        )

    def test_only_allowlisted_reversible_actions(self):
        self.assertEqual(
            propose_environment_action(
                signal_quality="high", consented=True,
                requested_action="MEDICATION_DELIVERY",
                within_user_bounds=True, device_available=True
            ),
            "ABSTAIN"
        )

    def test_schema_is_valid_json_and_versioned(self):
        schema_path = Path(__file__).parents[1] / "schemas" / "somnia-event.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["schema_version"]["const"], "0.1")
        self.assertIn("data_status", schema["required"])


if __name__ == "__main__":
    unittest.main()
