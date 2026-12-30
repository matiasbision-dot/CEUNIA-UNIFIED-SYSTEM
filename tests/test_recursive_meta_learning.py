import os
import tempfile
import unittest
from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia.recursive_meta_learning import RecursivePredictiveMetaLearner

class RecursiveMetaLearningTests(unittest.TestCase):
    def test_warmup_then_scores_prior_prediction(self):
        learner = RecursivePredictiveMetaLearner()
        first = learner.observe("sensor-a", 10, timestamp="2026-12-30T10:00:00Z")
        second = learner.observe("sensor-a", 12, timestamp="2026-12-30T10:00:01Z")
        self.assertEqual(first["evaluation_status"], "WARMUP")
        self.assertEqual(second["prediction"], 10.0)
        self.assertEqual(second["absolute_error"], 2.0)
        self.assertEqual(second["evaluation_status"], "SCORED")

    def test_meta_adaptation_is_bounded_and_predicts_next(self):
        learner = RecursivePredictiveMetaLearner(meta_depth=4)
        learner.observe("s", 0, timestamp="2026-12-30T10:00:00Z")
        for i, value in enumerate([10, 11, 12, 13, 14, 15], 1):
            result = learner.observe("s", value, timestamp=f"2026-12-30T10:00:{i:02d}Z")
            self.assertTrue(0.02 <= result["alpha"] <= 0.98)
        self.assertEqual(result["meta_depth"], 4)
        self.assertTrue(learner.predict("s")["available"])

    def test_streams_are_isolated_and_stream_id_is_not_persisted(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = VerifiableMemory(os.path.join(directory, "memory.sqlite3"))
            learner = RecursivePredictiveMetaLearner(ledger=ledger)
            result = learner.observe("private-sensor-name", 3.5,
                                     timestamp="2026-12-30T10:00:00Z")
            record = ledger.read(result["ledger_event_id"])
            self.assertNotIn("private-sensor-name", str(record["payload"]))
            self.assertNotEqual(learner.predict("private-sensor-name")["stream_ref"],
                                learner.predict("other-stream").get("stream_ref"))
            self.assertTrue(ledger.verify()["valid"])
            ledger.close()

    def test_restart_restores_verified_state_and_continues_learning(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "memory.sqlite3")
            ledger = VerifiableMemory(path)
            first = RecursivePredictiveMetaLearner(ledger=ledger, meta_depth=3)
            first.observe("sensor", 2.0, timestamp="2026-12-30T10:00:00Z")
            first.observe("sensor", 4.0, timestamp="2026-12-30T10:00:01Z")
            expected = first.predict("sensor")["prediction"]
            ledger.close()

            reopened = VerifiableMemory(path)
            restored = RecursivePredictiveMetaLearner(ledger=reopened, meta_depth=3)
            self.assertEqual(restored.predict("sensor")["prediction"], expected)
            self.assertEqual(restored.predict("sensor")["restored_events"], 2)
            continued = restored.observe("sensor", 5.0, timestamp="2026-12-30T10:00:02Z")
            self.assertEqual(continued["observations"], 3)
            self.assertTrue(reopened.verify()["valid"])
            reopened.close()

    def test_rejects_nonfinite_values_and_naive_timestamps(self):
        learner = RecursivePredictiveMetaLearner()
        with self.assertRaisesRegex(ValueError, "finite"):
            learner.observe("s", float("nan"))
        with self.assertRaisesRegex(ValueError, "timezone"):
            learner.observe("s", 1, timestamp="2026-12-30T10:00:00")

    def test_accepts_subsecond_observations_in_chronological_order(self):
        learner = RecursivePredictiveMetaLearner()
        first = learner.observe("s", 1, timestamp="2026-12-30T10:00:00Z")
        second = learner.observe("s", 2, timestamp="2026-12-30T10:00:00.100Z")
        self.assertLess(first["timestamp"], second["timestamp"])
        self.assertEqual(second["absolute_error"], 1.0)

    def test_rejects_out_of_order_observations(self):
        learner = RecursivePredictiveMetaLearner()
        learner.observe("s", 1, timestamp="2026-12-30T10:00:02Z")
        with self.assertRaisesRegex(ValueError, "chronological"):
            learner.observe("s", 2, timestamp="2026-12-30T10:00:01Z")

    def test_reset_and_unknown_prediction(self):
        learner = RecursivePredictiveMetaLearner()
        self.assertFalse(learner.reset("s"))
        self.assertFalse(learner.predict("s")["available"])
        learner.observe("s", 1)
        self.assertTrue(learner.reset("s"))
        self.assertFalse(learner.predict("s")["available"])

    def test_invalid_meta_depth_rejected(self):
        with self.assertRaisesRegex(ValueError, "meta_depth"):
            RecursivePredictiveMetaLearner(meta_depth=99)

if __name__ == "__main__":
    unittest.main()
