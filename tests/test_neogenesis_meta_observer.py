import unittest

from ceunia.integration.neogenesis_meta_observer import observe_neogenesis_runtime
from ceunia.neogenesis_runtime import (
    EvidenceLevel, EvolutionDecision, NeogenesisRuntime,
)


class NeogenesisMetaObserverTests(unittest.TestCase):
    def runtime(self):
        runtime = NeogenesisRuntime()
        runtime.observe(
            event_id="obs-1", occurred_at="2026-12-29T10:00:00Z",
            content="observed input", evidence_level=EvidenceLevel.PROVISIONAL,
            evidence_refs=("source:1",),
        )
        runtime.hypothesize(
            event_id="hyp-1", occurred_at="2026-12-29T10:01:00Z",
            content="candidate relation",
        )
        runtime.evaluate(
            event_id="eval-1", occurred_at="2026-12-29T10:02:00Z",
            content="verified outcome", evidence_level=EvidenceLevel.VERIFIED,
            evidence_refs=("test:1",),
        )
        runtime.evaluate(
            event_id="eval-negative", occurred_at="2026-12-29T10:03:00Z",
            content="negative finding retained", evidence_level=EvidenceLevel.NEGATIVE,
            evidence_refs=("counterexample:1",),
        )
        runtime.punto_albedrio(
            event_id="pa-1", occurred_at="2026-12-29T10:04:00Z",
            decision=EvolutionDecision.WAIT, rationale="review evidence",
            initiator="system", trigger="candidate_requires_review",
        )
        return runtime

    def test_runtime_events_are_classified_without_losing_negative_evidence(self):
        report = observe_neogenesis_runtime(self.runtime())
        self.assertEqual(report.observation_count, 5)
        self.assertEqual(report.observed_count, 0)
        self.assertEqual(report.provisional_count, 1)
        self.assertEqual(report.tested_count, 1)
        self.assertEqual(report.negative_count, 1)
        self.assertEqual(report.unknown_count, 2)
        self.assertEqual(report.evidence_ratio, 0.4)

    def test_order_one_excludes_hypotheses_evaluations_and_pa(self):
        report = observe_neogenesis_runtime(self.runtime(), order=1)
        self.assertEqual(report.observation_count, 1)
        self.assertEqual(report.observed_count, 0)
        self.assertEqual(report.provisional_count, 1)
        self.assertEqual(report.negative_count, 0)

    def test_meta_observation_is_read_only_and_deterministic(self):
        runtime = self.runtime()
        before = runtime.head_hash
        first = observe_neogenesis_runtime(runtime)
        second = observe_neogenesis_runtime(runtime)
        self.assertEqual(first.source_digest, second.source_digest)
        self.assertEqual(runtime.head_hash, before)
        self.assertEqual(len(runtime.events), 5)

    def test_invalid_runtime_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "runtime_must_be_NeogenesisRuntime"):
            observe_neogenesis_runtime(object())


if __name__ == "__main__":
    unittest.main()
