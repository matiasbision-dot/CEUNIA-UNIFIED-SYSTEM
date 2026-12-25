import unittest

from ceunia_integrations.sensorial import (
    SensorObservation, evaluate_observation, make_cer_event,
)


class SensorialIntegrationTests(unittest.TestCase):
    def observation(self, **overrides):
        values = dict(
            sensor_id="SENSOR-01",
            observed_at="2026-12-24T12:00:00Z",
            value=10.2,
            unit="kohm",
            source_kind="measured",
            calibration_id="CAL-001",
            temperature_c=22.0,
        )
        values.update(overrides)
        return SensorObservation(**values)

    def test_in_range_observation_recommends_continue(self):
        result = evaluate_observation(
            self.observation(), baseline_mean=10.0, baseline_std=1.0
        )
        self.assertEqual(result.status, "IN_RANGE")
        self.assertEqual(result.recommendation, "CONTINUE")

    def test_outlier_recommends_recalibration_not_actuation(self):
        result = evaluate_observation(
            self.observation(value=15.0), baseline_mean=10.0, baseline_std=1.0
        )
        self.assertEqual(result.status, "OUT_OF_RANGE")
        self.assertEqual(result.recommendation, "RECALIBRATE")

    def test_missing_calibration_abstains(self):
        result = evaluate_observation(
            self.observation(calibration_id=None),
            baseline_mean=10.0,
            baseline_std=1.0,
        )
        self.assertEqual(result.status, "UNVERIFIABLE")
        self.assertEqual(result.recommendation, "ABSTAIN")

    def test_non_finite_measurement_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_observation(
                self.observation(value=float("nan")),
                baseline_mean=10.0,
                baseline_std=1.0,
            )

    def test_cer_event_contains_hash_and_provenance(self):
        observation = self.observation(source_kind="simulated")
        assessment = evaluate_observation(
            observation, baseline_mean=10.0, baseline_std=1.0
        )
        event = make_cer_event(observation, assessment, event_id="EV-001")
        self.assertEqual(event["observation"]["source_kind"], "simulated")
        self.assertEqual(len(event["event_hash"]), 64)
        self.assertEqual(event["event_id"], "EV-001")


if __name__ == "__main__":
    unittest.main()
