import os
import tempfile
import unittest

from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.learning_engine import LearningEngine
from ceunia.omega12_verifiable_memory import VerifiableMemory


class LearningEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = VerifiableMemory(os.path.join(self.tmp.name, "learning.sqlite3"))
        self.memory = LivingMemoryEngine(self.ledger)
        self.engine = LearningEngine(self.memory)

    def tearDown(self):
        self.ledger.close()
        self.tmp.cleanup()

    def test_lower_is_better_records_positive_candidate_not_approved(self):
        result = self.engine.assess_experiment(
            metric_name="MAE", baseline=.40, candidate=.20, direction="lower",
            sample_count=32, evidence_refs=["run-01", "run-02"])
        self.assertEqual(result.outcome, "positive")
        self.assertAlmostEqual(result.relative_improvement_pct, 50.0)
        self.assertEqual(self.memory.get(result.memory_id)["status"], "candidate")
        self.assertEqual(self.memory.retrieve("MAE"), [])

    def test_higher_is_better_records_positive_candidate(self):
        result = self.engine.assess_experiment(
            metric_name="accuracy", baseline=.7, candidate=.8, direction="higher",
            sample_count=10, evidence_refs=["a", "b"])
        self.assertEqual(result.outcome, "positive")
        self.assertAlmostEqual(result.absolute_improvement, .1)

    def test_negative_and_neutral_results_are_preserved_as_candidates(self):
        negative = self.engine.assess_experiment(
            metric_name="latency", baseline=100, candidate=120, direction="lower",
            sample_count=5, evidence_refs=["a", "b"])
        neutral = self.engine.assess_experiment(
            metric_name="cost", baseline=1, candidate=1, direction="lower",
            sample_count=5, evidence_refs=["c", "d"])
        self.assertEqual(negative.outcome, "negative")
        self.assertEqual(neutral.outcome, "neutral")
        self.assertEqual(self.memory.get(negative.memory_id)["status"], "candidate")

    def test_requires_multiple_evidence_references_and_samples(self):
        with self.assertRaisesRegex(ValueError, "evidence_refs"):
            self.engine.assess_experiment(
                metric_name="MAE", baseline=1, candidate=.5, direction="lower",
                sample_count=5, evidence_refs=["only-one"])
        with self.assertRaisesRegex(ValueError, "sample_count"):
            self.engine.assess_experiment(
                metric_name="MAE", baseline=1, candidate=.5, direction="lower",
                sample_count=1, evidence_refs=["a", "b"])

    def test_rejects_nan_and_invalid_direction(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            self.engine.assess_experiment(
                metric_name="MAE", baseline=float("nan"), candidate=.5,
                direction="lower", sample_count=5, evidence_refs=["a", "b"])
        with self.assertRaisesRegex(ValueError, "direction"):
            self.engine.assess_experiment(
                metric_name="MAE", baseline=1, candidate=.5,
                direction="best", sample_count=5, evidence_refs=["a", "b"])

    def test_explicit_review_is_required_for_consolidation(self):
        result = self.engine.assess_experiment(
            metric_name="MAE", baseline=.4, candidate=.2, direction="lower",
            sample_count=32, evidence_refs=["run-01", "run-02"])
        review = self.engine.review(
            result.memory_id, reviewer="human-reviewer", decision="approve",
            rationale="Replicated across independent runs",
            evidence_refs=["review-01", "review-02"])
        self.assertEqual(review["to_status"], "approved")
        self.assertEqual(self.memory.get(result.memory_id)["status"], "approved")
        self.assertTrue(self.memory.verify()["valid"])


if __name__ == "__main__":
    unittest.main()
