import unittest

from experiments.neogenesis_task_equivalence import analyze_rows


def make_rows(n=24, minutes_a=20.0, minutes_b=20.0, diff_a=4.0, diff_b=4.0, pass_a=1, pass_b=1):
    rows = []
    for i in range(n):
        rows.append({
            "pair_id": "P01", "variant": "A",
            "completion_minutes": str(minutes_a + (i % 3) * 0.01),
            "acceptance_pass": str(pass_a),
            "perceived_difficulty": str(diff_a),
            "ambiguity": "0",
        })
        rows.append({
            "pair_id": "P01", "variant": "B",
            "completion_minutes": str(minutes_b + (i % 3) * 0.01),
            "acceptance_pass": str(pass_b),
            "perceived_difficulty": str(diff_b),
            "ambiguity": "0",
        })
    return rows


class TaskEquivalenceTests(unittest.TestCase):
    def test_identical_parallel_forms_pass_screen_with_sufficient_n(self):
        report = analyze_rows(make_rows(), iterations=1200, seed=17, min_per_arm=20)
        pair = report["pairs"]["P01"]
        self.assertTrue(pair["equivalence_cleared"])
        self.assertEqual(pair["status"], "SCREEN_PASS")

    def test_small_sample_is_not_cleared(self):
        report = analyze_rows(make_rows(n=5), iterations=1200, seed=17, min_per_arm=20)
        self.assertFalse(report["pairs"]["P01"]["equivalence_cleared"])
        self.assertFalse(report["pairs"]["P01"]["minimum_per_arm_met"])

    def test_material_time_difference_is_not_cleared(self):
        report = analyze_rows(make_rows(minutes_b=32.0), iterations=1200, seed=17, min_per_arm=20)
        self.assertFalse(report["pairs"]["P01"]["equivalence_cleared"])
        self.assertFalse(report["pairs"]["P01"]["checks"]["time"])

    def test_missing_variant_is_incomplete(self):
        rows = [row for row in make_rows() if row["variant"] == "A"]
        report = analyze_rows(rows, iterations=1200)
        self.assertEqual(report["pairs"]["P01"]["status"], "INCOMPLETE")

    def test_deterministic_bootstrap(self):
        rows = make_rows()
        first = analyze_rows(rows, iterations=1200, seed=99)
        second = analyze_rows(rows, iterations=1200, seed=99)
        self.assertEqual(first, second)

    def test_invalid_measurement_rejected(self):
        rows = make_rows()
        rows[0]["perceived_difficulty"] = "9"
        with self.assertRaises(ValueError):
            analyze_rows(rows, iterations=1200)


if __name__ == "__main__":
    unittest.main()
