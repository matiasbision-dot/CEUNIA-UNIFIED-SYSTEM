import unittest
from datetime import datetime, timezone

from core.intent_engine import (
    IntentHypothesis, IntentPolicy, IntentStatus, resolve_intention,
)


def h(i, confidence, evidence=("explicit user phrase",), **kwargs):
    return IntentHypothesis(i, "goal " + i, "outcome " + i, confidence, evidence, **kwargs)


class IntentEngineTests(unittest.TestCase):
    def test_resolves_clear_evidence_backed_intent(self):
        result = resolve_intention(
            [h("A", .91), h("B", .55)],
            now=datetime(2026, 12, 15, tzinfo=timezone.utc),
        )
        self.assertEqual(result.status, IntentStatus.RESOLVED.value)
        self.assertEqual(result.selected_intent_id, "A")
        self.assertEqual(len(result.record_hash), 64)

    def test_asks_when_competing_intents_are_close(self):
        result = resolve_intention([h("A", .83), h("B", .78)])
        self.assertEqual(result.status, IntentStatus.CLARIFICATION_REQUIRED.value)
        self.assertIsNone(result.selected_intent_id)
        self.assertIsNotNone(result.clarification_question)

    def test_does_not_resolve_without_evidence(self):
        result = resolve_intention([h("A", .99, evidence=())])
        self.assertEqual(result.status, IntentStatus.INSUFFICIENT_EVIDENCE.value)

    def test_low_confidence_does_not_guess(self):
        result = resolve_intention([h("A", .42)])
        self.assertEqual(result.status, IntentStatus.INSUFFICIENT_EVIDENCE.value)

    def test_intent_is_not_authorization(self):
        result = resolve_intention([h("A", .95, external_effect=True)])
        self.assertTrue(result.authorization_required)
        self.assertEqual(result.status, IntentStatus.RESOLVED.value)

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            resolve_intention([h("A", .9), h("A", .8)])

    def test_invalid_confidence_rejected(self):
        with self.assertRaises(ValueError):
            h("A", 1.5)

    def test_policy_thresholds_are_configurable(self):
        result = resolve_intention(
            [h("A", .65)],
            policy=IntentPolicy(minimum_confidence=.6, minimum_margin=.1),
        )
        self.assertEqual(result.status, IntentStatus.RESOLVED.value)


if __name__ == "__main__":
    unittest.main()
