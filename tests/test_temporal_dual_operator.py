import unittest
from ceunia_temporal_dual import TemporalDualOperator


class TemporalDualOperatorTests(unittest.TestCase):
    def test_canonical_sequence_candidate_and_state_difference(self):
        engine = TemporalDualOperator([3, 6, 9, 15])
        result = engine.observe_and_predict()
        self.assertEqual(result["past"]["retrospective_difference"], 6)
        self.assertEqual(result["future"]["prospective_candidate"], 24)
        self.assertEqual(result["index_semantics"], "logical observation index, not wall-clock time")

    def test_next_canonical_transition(self):
        engine = TemporalDualOperator([3, 6, 9, 15, 24])
        result = engine.observe_and_predict()
        self.assertEqual(result["past"]["retrospective_difference"], 9)
        self.assertEqual(result["future"]["prospective_candidate"], 39)

    def test_reveal_scores_candidate_only_after_outcome(self):
        engine = TemporalDualOperator([3, 6, 9, 15])
        engine.observe_and_predict()
        outcome = engine.reveal(24)
        self.assertEqual(outcome["absolute_errors"]["ceunia_candidate"], 0)
        self.assertEqual(engine.scorecard()["best_model"], "ceunia_candidate")

    def test_candidate_does_not_automatically_beat_baselines(self):
        engine = TemporalDualOperator([100, 101])
        result = engine.observe_and_predict()
        self.assertEqual(result["future"]["prospective_candidate"], 201)
        self.assertEqual(result["future"]["persistence_baseline"], 101)
        self.assertEqual(result["future"]["linear_extrapolation_baseline"], 102)
        outcome = engine.reveal(102)
        self.assertEqual(outcome["winner"], "linear_extrapolation")
        self.assertEqual(engine.scorecard()["best_model"], "linear_extrapolation")

    def test_cannot_overwrite_pending_prediction(self):
        engine = TemporalDualOperator([3, 6, 9, 15])
        engine.observe_and_predict()
        with self.assertRaises(ValueError):
            engine.observe_and_predict()
        with self.assertRaises(ValueError):
            engine.append_history([24])

    def test_append_history_is_atomic_on_invalid_batch(self):
        engine = TemporalDualOperator([3, 6])
        before = list(engine.history)
        with self.assertRaises(ValueError):
            engine.append_history([9, float("nan"), 15])
        self.assertEqual(engine.history, before)

    def test_requires_two_observations(self):
        engine = TemporalDualOperator([15])
        with self.assertRaises(ValueError):
            engine.observe_and_predict()

    def test_rejects_non_finite_observation(self):
        engine = TemporalDualOperator([3, 6])
        with self.assertRaises(ValueError):
            engine.reveal(float("nan"))


if __name__ == "__main__":
    unittest.main()
