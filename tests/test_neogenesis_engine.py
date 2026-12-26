import json
import unittest

from ceunia.neogenesis_engine import (
    NeogenesisEngine, NeogenesisObservation, PatternStatus,
)
from ceunia.neogenesis_runtime import NeogenesisRuntime


def observation(i, context, *, outcome="shared_artifact", provenance="observed",
                entities=("agent-a", "agent-b"), consented=None):
    return NeogenesisObservation(
        event_id=f"obs-{i}",
        occurred_at=f"2026-12-26T20:00:{i:02d}+00:00",
        entity_ids=entities,
        relation_type="co_creation",
        context_id=context,
        outcome=outcome,
        evidence_ref=f"artifact:{i}",
        consented_entity_ids=consented if consented is not None else entities,
        provenance=provenance,
    )


class NeogenesisEngineTests(unittest.TestCase):
    def test_recurring_new_pattern_emits_candidate_and_pa_wait(self):
        runtime = NeogenesisRuntime()
        engine = NeogenesisEngine(runtime)
        for i, context in enumerate(("ctx-a", "ctx-b", "ctx-c"), 1):
            engine.ingest(observation(i, context))
        result = engine.assess(occurred_at="2026-12-26T20:01:00+00:00")
        self.assertEqual(result[0].status, PatternStatus.CANDIDATE_REQUIRES_HUMAN_REVIEW)
        self.assertEqual(result[0].observed_events, 3)
        self.assertEqual(result[0].distinct_contexts, 3)
        self.assertEqual(runtime.events[-1].kind, "punto_albedrio")
        pa = json.loads(runtime.events[-1].content)
        self.assertEqual(pa["decision"], "wait")
        self.assertEqual(pa["authorization_status"], "not_granted")
        self.assertEqual(pa["execution_status"], "not_executed")
        self.assertTrue(runtime.verify_chain())

    def test_simulated_records_never_count_as_observed(self):
        engine = NeogenesisEngine()
        for i, context in enumerate(("ctx-a", "ctx-b", "ctx-c"), 1):
            engine.ingest(observation(i, context, provenance="simulated"))
        result = engine.assess(occurred_at="2026-12-26T20:01:00+00:00")
        self.assertEqual(result[0].status, PatternStatus.SIMULATED_ONLY)
        self.assertEqual(result[0].observed_events, 0)
        self.assertEqual(result[0].simulated_events_excluded, 3)

    def test_mixed_simulated_records_are_excluded_from_threshold(self):
        engine = NeogenesisEngine()
        engine.ingest(observation(1, "ctx-a"))
        engine.ingest(observation(2, "ctx-b"))
        engine.ingest(observation(3, "ctx-c", provenance="simulated"))
        result = engine.assess(occurred_at="2026-12-26T20:01:00+00:00")
        self.assertEqual(result[0].status, PatternStatus.INSUFFICIENT_EVIDENCE)
        self.assertEqual(result[0].observed_events, 2)
        self.assertEqual(result[0].simulated_events_excluded, 1)

    def test_known_reference_pattern_is_not_reported_as_new(self):
        key = NeogenesisEngine.pattern_key(("agent-a", "agent-b"), "co_creation")
        engine = NeogenesisEngine(reference_patterns=(key,))
        for i, context in enumerate(("ctx-a", "ctx-b", "ctx-c"), 1):
            engine.ingest(observation(i, context))
        result = engine.assess(occurred_at="2026-12-26T20:01:00+00:00")
        self.assertEqual(result[0].status, PatternStatus.KNOWN_PATTERN)
        self.assertEqual(result[0].novelty, 0.0)

    def test_insufficient_recurrence_does_not_emit_candidate(self):
        engine = NeogenesisEngine()
        engine.ingest(observation(1, "ctx-a"))
        engine.ingest(observation(2, "ctx-b"))
        result = engine.assess(occurred_at="2026-12-26T20:01:00+00:00")
        self.assertEqual(result[0].status, PatternStatus.INSUFFICIENT_EVIDENCE)

    def test_all_entities_must_consent(self):
        with self.assertRaisesRegex(ValueError, "every_entity_must_explicitly_consent"):
            observation(1, "ctx-a", consented=("agent-a",)).validate()

    def test_duplicate_event_id_is_rejected(self):
        engine = NeogenesisEngine()
        engine.ingest(observation(1, "ctx-a"))
        with self.assertRaisesRegex(ValueError, "duplicate_event_id"):
            engine.ingest(observation(1, "ctx-b"))

    def test_entity_ids_are_not_written_to_shared_runtime_payload(self):
        runtime = NeogenesisRuntime()
        engine = NeogenesisEngine(runtime)
        engine.ingest(observation(1, "ctx-a"))
        exported = runtime.export_jsonl()
        self.assertNotIn("agent-a", exported)
        self.assertNotIn("agent-b", exported)
        self.assertIn("entity_ids_stored", exported)

    def test_assessment_is_idempotent_for_same_evidence_snapshot(self):
        runtime = NeogenesisRuntime()
        engine = NeogenesisEngine(runtime)
        for i, context in enumerate(("ctx-a", "ctx-b", "ctx-c"), 1):
            engine.ingest(observation(i, context))
        engine.assess(occurred_at="2026-12-26T20:01:00+00:00")
        count = len(runtime.events)
        engine.assess(occurred_at="2026-12-26T20:02:00+00:00")
        self.assertEqual(len(runtime.events), count)

    def test_pattern_key_rejects_scalar_string(self):
        with self.assertRaisesRegex(ValueError, "entity_ids_must_be_an_iterable"):
            NeogenesisEngine.pattern_key("agent-a", "co_creation")

    def test_candidate_assessment_remains_idempotent_when_runtime_is_reused(self):
        runtime = NeogenesisRuntime()
        first = NeogenesisEngine(runtime)
        for i, context in enumerate(("ctx-a", "ctx-b", "ctx-c"), 1):
            first.ingest(observation(i, context))
        first.assess(occurred_at="2026-12-26T20:01:00+00:00")
        count = len(runtime.events)
        second = NeogenesisEngine(runtime)
        second.assess(occurred_at="2026-12-26T20:02:00+00:00")
        self.assertEqual(len(runtime.events), count)

    def test_invalid_threshold_rejected(self):
        with self.assertRaisesRegex(ValueError, "minimum_events_must_be_positive_integer"):
            NeogenesisEngine(minimum_events=True)


if __name__ == "__main__":
    unittest.main()
