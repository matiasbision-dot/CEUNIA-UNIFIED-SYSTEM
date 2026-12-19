import unittest

from ceunia.integration.metalquimia_singular import (
    CandidateStatus, EmergentValueCandidate, EssentialValue, SingularPerspective,
    ValueJudgement, ValueRelation, assess_metalquimia,
)


def perspective(pid, entity, kind):
    return SingularPerspective(
        pid, entity, kind, "shared-test-context",
        frozenset({EssentialValue.FREEDOM, EssentialValue.WISDOM}),
    )


class MetalquimiaSingularTests(unittest.TestCase):
    def setUp(self):
        self.human = perspective("perspective-human", "entity-human", "human")
        self.ai = perspective("perspective-ai", "entity-ai", "artificial")

    def test_pairwise_analysis_preserves_identity_and_values(self):
        result = assess_metalquimia(
            self.human, self.ai,
            [
                ValueJudgement(EssentialValue.FREEDOM, ValueRelation.TENSION,
                               "Different permission models.", ("evidence:1",)),
                ValueJudgement(EssentialValue.WISDOM, ValueRelation.COMPLEMENTARY,
                               "Different capabilities may complement.", ()),
            ],
        )
        self.assertEqual(result.perspective_ids,
                         ("perspective-human", "perspective-ai"))
        self.assertEqual(result.aggregate_score, None)
        self.assertEqual(result.unresolved_values, ())
        counts = dict(result.relation_counts)
        self.assertEqual(counts["TENSION"], 1)
        self.assertEqual(counts["COMPLEMENTARY"], 1)

    def test_unknown_is_not_silently_converted_to_alignment(self):
        result = assess_metalquimia(
            self.human, self.ai,
            [ValueJudgement(EssentialValue.FREEDOM, ValueRelation.UNKNOWN,
                            "Insufficient evidence.")],
        )
        counts = dict(result.relation_counts)
        self.assertEqual(counts["UNKNOWN"], 1)
        self.assertEqual(counts["ALIGNED"], 0)

    def test_duplicate_value_judgement_is_rejected(self):
        item = ValueJudgement(EssentialValue.FREEDOM, ValueRelation.ALIGNED, "same")
        with self.assertRaisesRegex(ValueError, "duplicate_value_judgement"):
            assess_metalquimia(self.human, self.ai, [item, item])

    def test_unassessed_shared_values_remain_explicit(self):
        result = assess_metalquimia(
            self.human, self.ai,
            [ValueJudgement(EssentialValue.FREEDOM, ValueRelation.ALIGNED, "Shared value.")],
        )
        self.assertEqual(result.unresolved_values, ("WISDOM",))

    def test_judgement_for_value_not_declared_by_both_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "declared_by_both_perspectives"):
            assess_metalquimia(
                self.human, self.ai,
                [ValueJudgement(EssentialValue.LIFE, ValueRelation.UNKNOWN, "Not shared.")],
            )

    def test_same_perspective_cannot_be_compared_with_itself(self):
        with self.assertRaisesRegex(ValueError, "distinct_ids"):
            assess_metalquimia(self.human, self.human, [])

    def test_same_entity_cannot_be_counted_as_two_singularities(self):
        other_view = perspective("other-view", "entity-human", "human")
        with self.assertRaisesRegex(ValueError, "distinct_entity_identity"):
            assess_metalquimia(self.human, other_view, [])

    def test_emergent_value_candidate_requires_two_origins(self):
        candidate = EmergentValueCandidate(
            "candidate-1", "reciprocal autonomy",
            "A proposed value describing mutual preservation of agency.",
            frozenset({"perspective-human"}), frozenset({EssentialValue.FREEDOM}),
            ("Both parties can revise permissions.",),
            ("One party silently overrides the other.",),
            "Revise if the concept adds no distinction beyond existing values.",
        )
        with self.assertRaisesRegex(ValueError, "two_singular_origins"):
            candidate.validate()

    def test_emergent_candidate_requires_counterexamples_and_stays_proposed(self):
        candidate = EmergentValueCandidate(
            "candidate-2", "reciprocal autonomy",
            "A proposed value describing mutual preservation of agency.",
            frozenset({"perspective-human", "perspective-ai"}),
            frozenset({EssentialValue.FREEDOM, EssentialValue.HARMONY}),
            ("Both parties can revise permissions.",),
            ("One party silently overrides the other.",),
            "Revise if it duplicates an existing value.",
        )
        candidate.validate()
        self.assertEqual(candidate.status, CandidateStatus.PROPOSED)

    def test_empty_counterexamples_are_rejected(self):
        candidate = EmergentValueCandidate(
            "candidate-3", "new value", "Definition.",
            frozenset({"p1", "p2"}), frozenset({EssentialValue.LIFE}),
            ("Example.",), (), "Revise when contradicted.",
        )
        with self.assertRaisesRegex(ValueError, "examples_and_counterexamples"):
            candidate.validate()


if __name__ == "__main__":
    unittest.main()
