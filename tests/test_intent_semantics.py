import unittest

from ceunia.intent_semantics import (
    SemanticEfficiency, build_intent_contract, evaluate_interaction,
    propose_reformulation,
)


class IntentSemanticsTests(unittest.TestCase):
    def test_complete_contract_is_ready_for_planning_only(self):
        contract = build_intent_contract(
            intent_id="i-1", original_expression="Find a concise report",
            objective="Research a topic", expected_result="A cited report",
            constraints=("Use primary sources",), minimal_context=("Topic X",),
            uncertainties=(), permissions=("read_public_sources",),
            success_criteria=("Claims have citations",),
        )
        self.assertTrue(contract.ready_for_planning)

    def test_missing_permissions_are_not_inferred(self):
        with self.assertRaisesRegex(ValueError, "permissions_not_declared"):
            build_intent_contract(
                intent_id="i-2", original_expression="Do it",
                objective="Complete task", expected_result="Finished",
                success_criteria=("Task complete",),
            )

    def test_missing_success_criteria_blocks_planning(self):
        with self.assertRaisesRegex(ValueError, "success_criteria_required"):
            build_intent_contract(
                intent_id="i-3", original_expression="Research",
                objective="Research", expected_result="Summary",
                permissions=("read_public_sources",),
            )

    def test_metrics_are_interaction_scoped_not_person_ranked(self):
        result = evaluate_interaction(SemanticEfficiency(.8, .9, .7, .6, .9, "high"))
        self.assertEqual(result["scope"], "INTERACTION_ONLY")
        self.assertFalse(result["person_ranking"])
        self.assertEqual(len(result["dimensions"]), 5)

    def test_complexity_and_accessibility_are_retained(self):
        result = evaluate_interaction(SemanticEfficiency(.8, .9, .7, .6, .9, "complex", "screen_reader"))
        self.assertEqual(result["context_complexity"], "complex")
        self.assertEqual(result["accessibility_adjustment"], "screen_reader")

    def test_boolean_is_not_accepted_as_numeric_score(self):
        with self.assertRaisesRegex(ValueError, "intent_precision_must_be_between_zero_and_one"):
            evaluate_interaction(SemanticEfficiency(True, .9, .7, .6, .9, "medium"))

    def test_out_of_range_score_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "resolvability_must_be_between_zero_and_one"):
            evaluate_interaction(SemanticEfficiency(.8, .9, .7, .6, 1.1, "medium"))

    def test_reformulation_never_replaces_original(self):
        proposal = propose_reformulation("Original, verbatim.", "Suggested version.", "Less ambiguity")
        self.assertEqual(proposal.original_expression, "Original, verbatim.")
        self.assertFalse(proposal.accepted)

    def test_reformulation_requires_rationale(self):
        with self.assertRaisesRegex(ValueError, "rationale_required"):
            propose_reformulation("Original", "Suggestion", "")


if __name__ == "__main__":
    unittest.main()
