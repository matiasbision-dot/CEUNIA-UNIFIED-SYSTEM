import unittest

from ceunia_integrations.sensorial import SensorObservation
from ceunia.integration.sensory_meta_observer import observe_sensor_observation


class SensoryMetaObserverTests(unittest.TestCase):
    def observation(self, **overrides):
        values = dict(
            sensor_id="ZB-SENS-001",
            observed_at="2026-12-30T12:00:00Z",
            value=10.2,
            unit="kohm",
            source_kind="measured",
            calibration_id="CAL-001",
            temperature_c=22.0,
        )
        values.update(overrides)
        return SensorObservation(**values)

    def test_measured_observation_flows_into_omega3_and_cer(self):
        result = observe_sensor_observation(
            self.observation(),
            baseline_mean=10.0,
            baseline_std=1.0,
            event_id="EV-ZB-001",
            known_singularity_ids=("zeunia.sensor_gateway",),
        )
        self.assertEqual(result.assessment.recommendation, "CONTINUE")
        self.assertEqual(result.meta_report.order, 3)
        self.assertEqual(result.meta_report.observed_count, 1)
        self.assertEqual(result.meta_report.simulated_count, 0)
        self.assertEqual(result.meta_report.coverage_ratio, 1.0)
        self.assertEqual(result.cer_event["event_id"], "EV-ZB-001")
        self.assertEqual(len(result.cer_event["event_hash"]), 64)

    def test_simulated_observation_is_not_counted_as_measured(self):
        result = observe_sensor_observation(
            self.observation(source_kind="simulated"),
            baseline_mean=10.0,
            baseline_std=1.0,
            event_id="EV-ZB-SIM-001",
        )
        self.assertEqual(result.meta_report.simulated_count, 1)
        self.assertEqual(result.meta_report.observed_count, 0)
        self.assertEqual(result.meta_report.evidence_ratio, 0.0)

    def test_missing_calibration_remains_unknown_and_abstains(self):
        result = observe_sensor_observation(
            self.observation(calibration_id=None),
            baseline_mean=10.0,
            baseline_std=1.0,
            event_id="EV-ZB-UNKNOWN-001",
        )
        self.assertEqual(result.assessment.recommendation, "ABSTAIN")
        self.assertEqual(result.meta_report.unknown_count, 1)
        self.assertEqual(result.meta_report.observed_count, 0)

    def test_invalid_sensor_field_types_fail_with_clear_errors(self):
        for overrides, message in (
            ({"sensor_id": None}, "sensor_id"),
            ({"unit": 7}, "unit"),
            ({"observed_at": None}, "observed_at"),
            ({"value": True}, "value"),
        ):
            with self.subTest(overrides=overrides):
                with self.assertRaisesRegex(ValueError, message):
                    self.observation(**overrides).validate()

    def test_cer_hash_is_deterministic_when_timestamp_is_supplied(self):
        from ceunia_integrations.sensorial import evaluate_observation, make_cer_event
        observation = self.observation()
        assessment = evaluate_observation(
            observation, baseline_mean=10.0, baseline_std=1.0
        )
        kwargs = dict(
            event_id="EV-DETERMINISTIC",
            created_at_utc="2026-12-30T12:00:00Z",
        )
        first = make_cer_event(observation, assessment, **kwargs)
        second = make_cer_event(observation, assessment, **kwargs)
        self.assertEqual(first["event_hash"], second["event_hash"])

    def test_invalid_previous_hash_is_rejected(self):
        from ceunia_integrations.sensorial import evaluate_observation, make_cer_event
        observation = self.observation()
        assessment = evaluate_observation(
            observation, baseline_mean=10.0, baseline_std=1.0
        )
        with self.assertRaisesRegex(ValueError, "previous_hash"):
            make_cer_event(observation, assessment, previous_hash="not-a-digest")

    def test_event_id_is_required_for_traceability(self):
        with self.assertRaisesRegex(ValueError, "event_id_required"):
            observe_sensor_observation(
                self.observation(),
                baseline_mean=10.0,
                baseline_std=1.0,
                event_id=" ",
            )

    def test_outlier_recommends_recalibration_without_actuation(self):
        result = observe_sensor_observation(
            self.observation(value=15.0),
            baseline_mean=10.0,
            baseline_std=1.0,
            event_id="EV-ZB-OUTLIER-001",
        )
        self.assertEqual(result.assessment.recommendation, "RECALIBRATE")
        self.assertEqual(result.meta_report.observed_count, 1)
        self.assertFalse(hasattr(result, "actuator_command"))


if __name__ == "__main__":
    unittest.main()
