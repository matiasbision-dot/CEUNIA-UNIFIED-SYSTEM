import json
import unittest
from dataclasses import replace

from ceunia.neogenesis_runtime import (
    EvidenceLevel, EvolutionDecision, EventKind, NeogenesisRuntime,
)


class NeogenesisRuntimeTests(unittest.TestCase):
    def test_observation_hypothesis_pa_and_outcome_form_chain(self):
        runtime = NeogenesisRuntime()
        runtime.observe(event_id="e1", occurred_at="2026-12-10T09:00:00-03:00",
                        content="A new routing pattern appeared.", evidence_refs=("run:123",))
        runtime.hypothesize(event_id="e2", occurred_at="2026-12-10T09:01:00-03:00",
                            content="The pattern may improve transfer.")
        checkpoint = runtime.punto_albedrio(
            event_id="e3", occurred_at="2026-12-10T09:02:00-03:00",
            decision=EvolutionDecision.WAIT,
            rationale="Evidence is provisional; run the holdout first.",
            evidence_refs=("run:123",))
        runtime.record_action_result(
            event_id="e4", occurred_at="2026-12-10T09:03:00-03:00",
            content="No deployment performed; evaluation remains pending.",
            evidence_level=EvidenceLevel.UNKNOWN)
        self.assertEqual(checkpoint.kind, EventKind.PUNTO_ALBEDRIO.value)
        self.assertEqual(json.loads(checkpoint.content)["decision"], "wait")
        self.assertTrue(runtime.verify_chain())

    def test_pa_records_basis_hash_and_does_not_execute(self):
        runtime = NeogenesisRuntime()
        observation = runtime.observe(event_id="obs", occurred_at="2026-12-10T10:00:00Z",
                                      content="Observed change.")
        checkpoint = runtime.punto_albedrio(
            event_id="pa", occurred_at="2026-12-10T10:01:00Z",
            decision="continue", rationale="No regression found.")
        self.assertEqual(checkpoint.basis_hash, observation.digest)
        self.assertEqual(len(runtime.events), 2)

    def test_duplicate_event_id_rejected(self):
        runtime = NeogenesisRuntime()
        runtime.observe(event_id="x", occurred_at="2026-12-10T10:00:00Z", content="a")
        with self.assertRaises(ValueError):
            runtime.observe(event_id="x", occurred_at="2026-12-10T10:01:00Z", content="b")

    def test_timezone_required(self):
        runtime = NeogenesisRuntime()
        with self.assertRaises(ValueError):
            runtime.observe(event_id="x", occurred_at="2026-12-10T10:00:00", content="a")

    def test_events_must_be_appended_chronologically_across_offsets(self):
        runtime = NeogenesisRuntime()
        runtime.observe(event_id="later", occurred_at="2026-12-10T10:00:00Z", content="later")
        with self.assertRaisesRegex(ValueError, "chronological"):
            runtime.observe(event_id="earlier", occurred_at="2026-12-10T06:59:59-03:00", content="earlier")
        self.assertEqual(len(runtime.events), 1)
        self.assertTrue(runtime.verify_chain())

    def test_equivalent_timezone_offsets_are_compared_as_instants(self):
        runtime = NeogenesisRuntime()
        first = runtime.observe(event_id="a", occurred_at="2026-12-10T10:00:00-03:00", content="first")
        second = runtime.observe(event_id="b", occurred_at="2026-12-10T13:00:00Z", content="same instant")
        self.assertEqual(first.occurred_at, "2026-12-10T13:00:00Z")
        self.assertEqual(second.occurred_at, "2026-12-10T13:00:00Z")
        self.assertTrue(runtime.verify_chain())

    def test_event_id_surrounding_whitespace_rejected(self):
        runtime = NeogenesisRuntime()
        with self.assertRaises(ValueError):
            runtime.observe(event_id=" x ", occurred_at="2026-12-10T10:00:00Z", content="a")

    def test_empty_rationale_rejected(self):
        runtime = NeogenesisRuntime()
        with self.assertRaises(ValueError):
            runtime.punto_albedrio(event_id="pa", occurred_at="2026-12-10T10:00:00Z",
                                   decision="wait", rationale=" ")

    def test_invalid_decision_rejected(self):
        runtime = NeogenesisRuntime()
        with self.assertRaises(ValueError):
            runtime.punto_albedrio(event_id="pa", occurred_at="2026-12-10T10:00:00Z",
                                   decision="deploy", rationale="Not a valid PA decision.")

    def test_hash_chain_detects_tampering(self):
        runtime = NeogenesisRuntime()
        runtime.observe(event_id="x", occurred_at="2026-12-10T10:00:00Z", content="a")
        runtime._events[0] = replace(runtime._events[0], content="tampered")
        self.assertFalse(runtime.verify_chain())

    def test_chain_verifier_detects_non_monotonic_tampered_timestamp(self):
        runtime = NeogenesisRuntime()
        runtime.observe(event_id="a", occurred_at="2026-12-10T10:00:00Z", content="first")
        runtime.observe(event_id="b", occurred_at="2026-12-10T10:01:00Z", content="second")
        runtime._events[1] = replace(runtime._events[1], occurred_at="2026-12-10T09:59:00Z")
        self.assertFalse(runtime.verify_chain())

    def test_negative_evidence_is_preserved(self):
        runtime = NeogenesisRuntime()
        event = runtime.evaluate(
            event_id="negative-1", occurred_at="2026-12-10T10:00:00Z",
            content="The candidate regressed on the holdout.",
            evidence_level=EvidenceLevel.NEGATIVE,
            evidence_refs=("artifact:negative-1",))
        self.assertEqual(event.evidence_level, "negative")
        self.assertTrue(runtime.verify_chain())


if __name__ == "__main__":
    unittest.main()
