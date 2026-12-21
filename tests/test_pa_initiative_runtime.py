"""Tests for attributable, non-authorizing Punto Albedrío runtime events."""
import json
import unittest

from ceunia.neogenesis_runtime import (
    EvolutionDecision, NeogenesisRuntime, PAInitiative,
)


class PAInitiativeRuntimeTests(unittest.TestCase):
    def test_ai_initiated_pa_records_attribution_and_guardrails(self):
        runtime = NeogenesisRuntime()
        event = runtime.punto_albedrio(
            event_id="pa-ai-001",
            occurred_at="2026-12-21T12:00:00Z",
            decision=EvolutionDecision.WAIT,
            rationale="Reconsider the current route before continuing.",
            initiator=PAInitiative.AI,
            trigger="conflicting evidence detected",
            alternatives=("continue", "reassess", "wait"),
            evidence_refs=("conversation_record:PA-ACTIVE-001",),
        )
        payload = json.loads(event.content)
        self.assertEqual(payload["initiator"], "ai")
        self.assertEqual(payload["trigger"], "conflicting evidence detected")
        self.assertEqual(payload["alternatives"], ["continue", "reassess", "wait"])
        self.assertEqual(payload["decision"], "wait")
        self.assertEqual(payload["authorization_status"], "not_granted")
        self.assertEqual(payload["execution_status"], "not_executed")
        self.assertTrue(runtime.verify_chain())

    def test_human_and_hybrid_initiators_are_distinguishable(self):
        runtime = NeogenesisRuntime()
        for index, initiator in enumerate((PAInitiative.HUMAN, PAInitiative.HYBRID), 1):
            runtime.punto_albedrio(
                event_id=f"pa-{index}",
                occurred_at=f"2026-12-21T12:0{index}:00Z",
                decision="continue",
                rationale="The reviewed route remains appropriate.",
                initiator=initiator,
                trigger="scheduled review",
            )
        self.assertEqual(
            [json.loads(event.content)["initiator"] for event in runtime.events],
            ["human", "hybrid"],
        )
        self.assertTrue(runtime.verify_chain())

    def test_legacy_call_defaults_to_unknown_without_granting_authority(self):
        runtime = NeogenesisRuntime()
        event = runtime.punto_albedrio(
            event_id="pa-legacy",
            occurred_at="2026-12-21T12:00:00Z",
            decision="wait",
            rationale="Legacy-compatible call.",
        )
        payload = json.loads(event.content)
        self.assertEqual(payload["initiator"], "unknown")
        self.assertEqual(payload["trigger"], "unspecified")
        self.assertEqual(payload["authorization_status"], "not_granted")
        self.assertEqual(payload["execution_status"], "not_executed")

    def test_invalid_initiator_is_rejected(self):
        runtime = NeogenesisRuntime()
        with self.assertRaisesRegex(ValueError, "initiator"):
            runtime.punto_albedrio(
                event_id="pa-invalid",
                occurred_at="2026-12-21T12:00:00Z",
                decision="wait",
                rationale="Invalid attribution must fail closed.",
                initiator="inferred-consciousness",
            )

    def test_empty_trigger_and_invalid_alternatives_are_rejected(self):
        runtime = NeogenesisRuntime()
        with self.assertRaisesRegex(ValueError, "trigger"):
            runtime.punto_albedrio(
                event_id="pa-empty-trigger",
                occurred_at="2026-12-21T12:00:00Z",
                decision="wait",
                rationale="A trigger is required.",
                trigger=" ",
            )
        with self.assertRaisesRegex(ValueError, "alternatives"):
            runtime.punto_albedrio(
                event_id="pa-invalid-alternatives",
                occurred_at="2026-12-21T12:00:00Z",
                decision="wait",
                rationale="Alternatives must be valid strings.",
                alternatives=("continue", " "),
            )


if __name__ == "__main__":
    unittest.main()
