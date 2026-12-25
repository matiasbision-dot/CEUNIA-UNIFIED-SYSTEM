import unittest

from chronocrystal import analyze_series, point_albedrio


class ChronocrystalTests(unittest.TestCase):
    def test_periodic_series_has_expected_lag(self):
        result = analyze_series([0, 1, 0, -1] * 8, max_lag=8, tolerance=0.0)
        self.assertEqual(result.dominant_lag, 4)
        self.assertAlmostEqual(result.autocorrelation[4], 1.0)

    def test_autocorrelation_is_bounded(self):
        result = analyze_series([0, 1, 4, 2, 8, 3, 7, 1], max_lag=7)
        for value in result.autocorrelation.values():
            if value is not None:
                self.assertGreaterEqual(value, -1.0)
                self.assertLessEqual(value, 1.0)

    def test_constant_series_has_undefined_correlations(self):
        result = analyze_series([2, 2, 2, 2, 2])
        self.assertTrue(all(value is None for value in result.autocorrelation.values()))

    def test_short_series_rejected(self):
        with self.assertRaises(ValueError):
            analyze_series([1, 2, 3])

    def test_invalid_min_points_rejected(self):
        with self.assertRaises(ValueError):
            analyze_series([1, 2, 3], min_points=1)

    def test_non_finite_values_rejected(self):
        with self.assertRaises(ValueError):
            analyze_series([1, 2, float("nan"), 4])

    def test_pa_abstains_on_missing_evidence(self):
        result = point_albedrio(
            data_quality="invalid", calibration_valid=False,
            candidate_error=None, baseline_error=1.0,
        )
        self.assertEqual(result["recommendation"], "ABSTAIN")

    def test_pa_keeps_unvalidated_candidate_in_shadow(self):
        result = point_albedrio(
            data_quality="valid", calibration_valid=True,
            candidate_error=0.8, baseline_error=1.0,
        )
        self.assertEqual(result["reason"], "shadow_mode_until_oos_validation")

    def test_pa_rejects_negative_error_metrics(self):
        with self.assertRaises(ValueError):
            point_albedrio(
                data_quality="valid", calibration_valid=True,
                candidate_error=-0.1, baseline_error=1.0,
            )


if __name__ == "__main__":
    unittest.main()
