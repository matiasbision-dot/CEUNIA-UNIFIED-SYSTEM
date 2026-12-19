import unittest
from ceunia_temporal_dual import TemporalDualOperator


class TemporalDualOperatorTests(unittest.TestCase):
    def test_user_sequence_dual_reading(self):
        engine = TemporalDualOperator([3, 6, 9, 15])
        result = engine.observe_and_predict()
        self.assertEqual(result["past"]["reconstructed_previous_state"], 6)
        self.assertEqual(result["future"]["ceunia_candidate"], 24)

    def test_next_transition(self):
        engine = TemporalDualOperator([3, 6, 9, 15, 24])
        result = engine.observe_and_predict()
        self.assertEqual(result["past"]["reconstructed_previous_state"], 9)
        self.assertEqual(result["future"]["ceunia_candidate"], 39)

    def test_prediction_is_scored_after_reveal(self):
        engine = TemporalDualOperator([3, 6, 9, 15])
        engine.observe_and_predict()
        outcome = engine.reveal(24)
        self.assertEqual(outcome["absolute_errors"]["ceunia"], 0)
        self.assertEqual(engine.scorecard()["best_model"], "ceunia")

    def test_requires_two_observations(self):
        engine = TemporalDualOperator([15])
        with self.assertRaises(ValueError):
            engine.observe_and_predict()


if __name__ == "__main__":
    unittest.main()
