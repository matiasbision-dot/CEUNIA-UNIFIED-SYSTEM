"""Integration tests for contextual Potenciador recommendations in NEOGÉNESIS."""
import json
import unittest

from ceunia.contextual_potentiator import CandidateEvidence, Recommendation
from ceunia.neogenesis_runtime import NeogenesisRuntime, PAInitiative


class ContextualPotenciatorRuntimeTests(unittest.TestCase):
    def test_eligible_candidate_becomes_ai_attributed_pa_checkpoint(self):
        runtime = NeogenesisRuntime()
        selection, event = runtime.recommend_potentiation(
            event_id="potenciador-pa-001",
            occurred_at="2026-12-21T13:00:00Z",
            context="delayed_coupling",
            candidates=(CandidateEvidence(
                name="potercia_candidate",
                context="delayed_coupling",
                sample_count=500,
                baseline_loss=0.50,
                candidate_loss=0.45,
                incremental_cost=0.10,
                risk=0.10,
                inertia=0.20,
                evidence_refs=("benchmark:delayed-001",),
            ),),
            initiator=PAInitiative.AI,
        )
        payload = json.loads(event.content)
        rationale = json.loads(payload["rationale"])
        self.assertEqual(selection.recommendation, Recommendation.POTENTIATE)
        self.assertEqual(payload["decision"], "transform")
        self.assertEqual(payload["initiator"], "ai")
        self.assertEqual(payload["trigger"], "contextual_potentiator_omega2")
        self.assertEqual(rationale["recommendation"], "potentiate")
        self.assertEqual(payload["authorization_status"], "not_granted")
        self.assertEqual(payload["execution_status"], "not_executed")
        self.assertEqual(event.evidence_refs, ("benchmark:delayed-001",))
        self.assertTrue(runtime.verify_chain())

    def test_missing_context_evidence_records_wait_not_execution(self):
        runtime = NeogenesisRuntime()
        selection, event = runtime.recommend_potentiation(
            event_id="potenciador-pa-wait",
            occurred_at="2026-12-21T13:01:00Z",
            context="unseen_context",
            candidates=(),
        )
        payload = json.loads(event.content)
        self.assertEqual(selection.recommendation, Recommendation.WAIT_FOR_EVIDENCE)
        self.assertEqual(payload["decision"], "wait")
        self.assertEqual(payload["authorization_status"], "not_granted")
        self.assertEqual(payload["execution_status"], "not_executed")
        self.assertTrue(runtime.verify_chain())

    def test_guardrail_failure_keeps_baseline(self):
        runtime = NeogenesisRuntime()
        selection, event = runtime.recommend_potentiation(
            event_id="potenciador-pa-baseline",
            occurred_at="2026-12-21T13:02:00Z",
            context="smooth",
            candidates=(CandidateEvidence(
                name="high_cost_candidate", context="smooth", sample_count=500,
                baseline_loss=0.50, candidate_loss=0.40,
                incremental_cost=0.90,
            ),),
        )
        self.assertEqual(selection.recommendation, Recommendation.KEEP_BASELINE)
        self.assertEqual(json.loads(event.content)["decision"], "continue")
        self.assertTrue(runtime.verify_chain())

    def test_rejects_untyped_candidate_input(self):
        runtime = NeogenesisRuntime()
        with self.assertRaisesRegex(ValueError, "candidate_evidence"):
            runtime.recommend_potentiation(
                event_id="potenciador-pa-invalid",
                occurred_at="2026-12-21T13:03:00Z",
                context="smooth",
                candidates=({"name": "untrusted"},),
            )


if __name__ == "__main__":
    unittest.main()
