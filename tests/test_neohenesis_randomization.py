import unittest

from experiments.neohenesis_randomization import build_schedule, validate_schedule


class NeohenesisRandomizationTests(unittest.TestCase):
    def test_schedule_is_complete_and_balanced(self):
        rows = build_schedule(12, 20261209)
        validate_schedule(rows, 12)
        self.assertEqual(len(rows), 384)
        self.assertEqual(len({(r["participant_id"], r["task_id"]) for r in rows}), 96)
        self.assertEqual(len({(r["participant_id"], r["task_id"], r["condition"]) for r in rows}), 384)

    def test_schedule_is_deterministic(self):
        self.assertEqual(build_schedule(12, 17), build_schedule(12, 17))
        self.assertNotEqual(build_schedule(12, 17), build_schedule(12, 18))

    def test_requires_multiple_of_four_participants(self):
        with self.assertRaises(ValueError):
            build_schedule(10, 1)


if __name__ == "__main__":
    unittest.main()
