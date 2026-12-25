import os
import tempfile
import unittest

from ceunia.learning_engine import LearningEngine
from ceunia.learning_signals import LearningSignals
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.omega12_verifiable_memory import VerifiableMemory


class LearningSignalsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = VerifiableMemory(os.path.join(self.tmp.name, "signals.sqlite3"))
        self.memory = LivingMemoryEngine(self.ledger)
        self.learning = LearningEngine(self.memory)
        self.signals = LearningSignals(self.memory)

    def tearDown(self):
        self.ledger.close()
        self.tmp.cleanup()

    def add(self, baseline, candidate, refs, reviewer):
        result = self.learning.assess_experiment(
            metric_name="MAE", baseline=baseline, candidate=candidate,
            direction="lower", sample_count=8, evidence_refs=refs)
        self.learning.review(
            result.memory_id, reviewer=reviewer, decision="approve",
            rationale="Reviewed evidence and context", evidence_refs=refs)
        return result.memory_id

    def test_recurrence_requires_distinct_approved_records_and_refs(self):
        self.add(.4, .3, ["run-a", "run-b"], "reviewer-a")
        self.add(.5, .4, ["run-c", "run-d"], "reviewer-b")
        signals = self.signals.analyze(min_recurrence=2)
        recurrence = [s for s in signals if s.kind == "recurrence"]
        self.assertEqual(len(recurrence), 1)
        self.assertEqual(recurrence[0].metric_name, "mae")
        self.assertEqual(len(recurrence[0].memory_ids), 2)
        self.assertEqual(len(recurrence[0].evidence_refs), 4)

    def test_contradiction_flags_positive_and_negative_without_resolving(self):
        self.add(.4, .3, ["run-a", "run-b"], "reviewer-a")
        self.add(.4, .5, ["run-c", "run-d"], "reviewer-b")
        signals = self.signals.analyze()
        contradiction = [s for s in signals if s.kind == "contradiction"]
        self.assertEqual(len(contradiction), 1)
        self.assertEqual(set(contradiction[0].outcomes), {"negative", "positive"})
        self.assertIn("inspect context", contradiction[0].explanation)

    def test_unapproved_candidates_are_not_analyzed(self):
        self.learning.assess_experiment(
            metric_name="MAE", baseline=.4, candidate=.2, direction="lower",
            sample_count=8, evidence_refs=["run-a", "run-b"])
        self.assertEqual(self.signals.analyze(), [])

    def test_min_recurrence_must_be_at_least_two(self):
        with self.assertRaisesRegex(ValueError, "min_recurrence"):
            self.signals.analyze(min_recurrence=1)


if __name__ == "__main__":
    unittest.main()
