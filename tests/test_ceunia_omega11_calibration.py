import unittest

from ceunia.omega11_calibration import (
    DIMENSIONS, SYNTHETIC_ONLY, analyze_ratings, make_synthetic_cases,
    weighted_cohens_kappa,
)


def row(case_id, a, b):
    return {"case_id": case_id, "ratings": {
        "rater_a": {d: a for d in DIMENSIONS},
        "rater_b": {d: b for d in DIMENSIONS},
    }}


class Omega11CalibrationTests(unittest.TestCase):
    def test_synthetic_generator_is_deterministic(self):
        self.assertEqual(make_synthetic_cases(n_cases=12, seed=7),
                         make_synthetic_cases(n_cases=12, seed=7))

    def test_perfect_agreement_kappa_one(self):
        result = weighted_cohens_kappa([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
        self.assertAlmostEqual(result["kappa"], 1.0)

    def test_disagreement_reduces_agreement(self):
        perfect = weighted_cohens_kappa([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
        noisy = weighted_cohens_kappa([1, 2, 3, 4, 5], [5, 2, 4, 1, 3])
        self.assertLess(noisy["kappa"], perfect["kappa"])

    def test_missing_is_not_sixth_category_and_is_reported(self):
        result = analyze_ratings([row("a", 3, 3), row("b", 4, 4)])
        self.assertEqual(result["dimensions"]["D1"]["n_joint"], 2)
        records = [row("a", 3, 3)]
        records[0]["ratings"]["rater_a"]["D1"] = None
        report = analyze_ratings(records)
        self.assertEqual(report["dimensions"]["D1"]["n_joint"], 0)
        self.assertEqual(report["dimensions"]["D1"]["missing_rater_a"], 1)

    def test_invalid_scores_rejected(self):
        with self.assertRaisesRegex(ValueError, "ratings_must"):
            weighted_cohens_kappa([0], [2])
        with self.assertRaisesRegex(ValueError, "ratings_must"):
            weighted_cohens_kappa([True], [2])

    def test_degenerate_expected_disagreement_is_null_not_zero(self):
        result = weighted_cohens_kappa([5, 5, 5], [5, 5, 5])
        self.assertIsNone(result["kappa"])
        self.assertEqual(result["reason"], "expected_disagreement_is_zero")

    def test_report_is_explicitly_synthetic_only_and_flags_cases(self):
        records = [row("a", 1, 5)]
        report = analyze_ratings(records)
        self.assertEqual(report["status"], SYNTHETIC_ONLY)
        self.assertFalse(report["human_rater_reliability_validated"])
        self.assertFalse(report["threshold_applied"])
        self.assertTrue(report["flagged_cases"])

    def test_generator_validates_arguments(self):
        with self.assertRaises(ValueError):
            make_synthetic_cases(n_cases=0)
        with self.assertRaises(ValueError):
            make_synthetic_cases(noise_rate=1.1)


    def test_duplicate_case_ids_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate_case_id"):
            analyze_ratings([row("same", 2, 2), row("same", 3, 3)])

    def test_malformed_record_rejected(self):
        with self.assertRaisesRegex(ValueError, "two_rater_dimension_maps_required"):
            analyze_ratings([{"case_id": "x", "ratings": {}}])

    def test_unequal_rating_lengths_rejected(self):
        with self.assertRaisesRegex(ValueError, "equal_length"):
            weighted_cohens_kappa([1, 2], [1])


    def test_minimal_evaluation_schema_is_parseable_and_blinded(self):
        import json
        from pathlib import Path

        schema_path = Path(__file__).resolve().parents[1] / "schemas" / "omega11_evaluation_record.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        properties = schema["properties"]
        for forbidden in ("name", "email", "phone", "address", "condition", "participant_name", "ip_address"):
            self.assertNotIn(forbidden, properties)
        self.assertEqual(set(properties["scores"]["required"]), {"D1", "D2", "D3", "D4", "D5"})
        self.assertEqual(properties["evaluator_inferred_condition"]["enum"], ["yes", "no", "unsure"])


if __name__ == "__main__":
    unittest.main()
