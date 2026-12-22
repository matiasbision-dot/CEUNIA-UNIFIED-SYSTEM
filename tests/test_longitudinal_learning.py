import os
import tempfile
import unittest

from ceunia.learning_engine import LearningEngine
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.longitudinal_learning import LongitudinalLearning
from ceunia.omega12_verifiable_memory import VerifiableMemory


class LongitudinalLearningTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = VerifiableMemory(os.path.join(self.tmp.name, "longitudinal.sqlite3"))
        self.memory = LivingMemoryEngine(self.ledger)
        self.engine = LearningEngine(self.memory)
        self.review = LongitudinalLearning(self.memory)

    def tearDown(self):
        self.ledger.close()
        self.tmp.cleanup()

    def add(self, metric, baseline, candidate, refs, reviewer):
        result = self.engine.assess_experiment(
            metric_name=metric, baseline=baseline, candidate=candidate,
            direction="lower", sample_count=12, evidence_refs=refs)
        self.engine.review(
            result.memory_id, reviewer=reviewer, decision="approve",
            rationale="Independent review of the evidence",
            evidence_refs=refs)
        return result.memory_id

    def test_builds_ordered_history_and_flags_descriptive_outcome_change(self):
        first = self.add("MAE", .5, .4, ["run-1", "run-2"], "reviewer-1")
        second = self.add("MAE", .5, .6, ["run-3", "run-4"], "reviewer-2")
        report = self.review.review(metric_name="MAE")
        self.assertEqual(len(report), 1)
        self.assertEqual(report[0].metric_name, "mae")
        self.assertEqual({x.memory_id for x in report[0].observations}, {first, second})
        self.assertEqual(set(report[0].outcome_sequence), {"positive", "negative"})
        self.assertTrue(report[0].outcome_changed)
        self.assertEqual(len(report[0].evidence_refs), 4)

    def test_unapproved_records_are_excluded(self):
        self.engine.assess_experiment(
            metric_name="MAE", baseline=.5, candidate=.2, direction="lower",
            sample_count=12, evidence_refs=["run-1", "run-2"])
        self.assertEqual(self.review.review(), [])

    def test_filters_metrics_without_cross_group_comparison(self):
        self.add("MAE", .5, .4, ["run-1", "run-2"], "reviewer-1")
        self.add("latency", 100, 90, ["run-3", "run-4"], "reviewer-2")
        report = self.review.review(metric_name="latency")
        self.assertEqual([item.metric_name for item in report], ["latency"])

    def test_invalid_filters_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "limit"):
            self.review.review(limit=0)
        with self.assertRaisesRegex(ValueError, "metric_name"):
            self.review.review(metric_name=" ")

    def test_report_discloses_comparability_limitations(self):
        self.add("MAE", .5, .4, ["run-1", "run-2"], "reviewer-1")
        report = self.review.review()
        self.assertTrue(any("cohorts" in item for item in report[0].limitations))

    def test_malformed_approved_learning_record_is_ignored(self):
        record = self.memory.store(
            content="Experiment MAE: positive result; baseline=broken",
            memory_type="learning_candidate",
            source="test",
            evidence_refs=["run-a", "run-b"],
            context="sample_count=12",
        )
        self.memory.consolidate(
            record["memory_id"], reviewer="reviewer",
            rationale="Malformed fixture must not crash the reader",
            evidence_refs=["review-a", "review-b"],
        )
        self.assertEqual(self.review.review(), [])


if __name__ == "__main__":
    unittest.main()
