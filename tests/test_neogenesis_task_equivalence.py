import unittest

from experiments.neogenesis_task_equivalence import analyze_rows


def make_rows(n=250, minutes_a=20.0, minutes_b=20.0, diff_a=4.0, diff_b=4.0, pass_a=1, pass_b=1, ambiguity_a=0, ambiguity_b=0):
    rows = []
    for i in range(n):
        rows.append({
            "pair_id": "P01", "reviewer_code": f"A-{i}",
            "variant": "A",
            "completion_minutes": str(minutes_a + (i % 3) * 0.01),
            "acceptance_pass": str(pass_a),
            "perceived_difficulty": str(diff_a),
            "ambiguity": str(ambiguity_a),
        })
        rows.append({
            "pair_id": "P01", "reviewer_code": f"B-{i}",
            "variant": "B",
            "completion_minutes": str(minutes_b + (i % 3) * 0.01),
            "acceptance_pass": str(pass_b),
            "perceived_difficulty": str(diff_b),
            "ambiguity": str(ambiguity_b),
        })
    return rows


class TaskEquivalenceTests(unittest.TestCase):
    def test_identical_parallel_forms_pass_screen_with_sufficient_precision(self):
        report = analyze_rows(make_rows(), min_per_arm=20)
        pair = report["pairs"]["P01"]
        self.assertTrue(pair["equivalence_cleared"])
        self.assertEqual(pair["status"], "SCREEN_PASS")
        self.assertEqual(report["schema_version"], "1.1")

    def test_small_sample_all_pass_does_not_create_false_equivalence(self):
        report = analyze_rows(make_rows(n=24), min_per_arm=20)
        pair = report["pairs"]["P01"]
        self.assertFalse(pair["equivalence_cleared"])
        self.assertFalse(pair["checks"]["acceptance_pass_rate"])

    def test_material_time_difference_is_not_cleared(self):
        report = analyze_rows(make_rows(minutes_b=32.0), min_per_arm=20)
        self.assertFalse(report["pairs"]["P01"]["equivalence_cleared"])
        self.assertFalse(report["pairs"]["P01"]["checks"]["time"])

    def test_material_ambiguity_difference_is_not_cleared(self):
        report = analyze_rows(make_rows(ambiguity_b=1), min_per_arm=20)
        self.assertFalse(report["pairs"]["P01"]["equivalence_cleared"])
        self.assertFalse(report["pairs"]["P01"]["checks"]["ambiguity_rate"])

    def test_missing_variant_is_incomplete(self):
        rows = [row for row in make_rows() if row["variant"] == "A"]
        report = analyze_rows(rows)
        self.assertEqual(report["pairs"]["P01"]["status"], "INCOMPLETE")

    def test_same_reviewer_cannot_assess_both_variants_of_a_pair(self):
        rows = make_rows(n=2)
        rows[1]["reviewer_code"] = rows[0]["reviewer_code"]
        with self.assertRaisesRegex(ValueError, "only one variant"):
            analyze_rows(rows)

    def test_invalid_measurement_rejected(self):
        rows = make_rows()
        rows[0]["perceived_difficulty"] = "9"
        with self.assertRaises(ValueError):
            analyze_rows(rows)


if __name__ == "__main__":
    unittest.main()
