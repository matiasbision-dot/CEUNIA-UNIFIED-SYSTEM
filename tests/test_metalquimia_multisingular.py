import unittest
from datetime import datetime, timezone

from ceunia.integration.metalquimia_singular import (
    EssentialValue, SingularPerspective, ValueJudgement, ValueRelation,
)
from ceunia.integration.metalquimia_multisingular import (
    PairwiseValueJudgement, RelationalObservation, assess_multisingular_network,
)

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)


def member(pid, eid):
    return SingularPerspective(
        pid, eid, "test-entity", "network-context",
        frozenset({EssentialValue.FREEDOM, EssentialValue.WISDOM}),
    )


def judgement(left, right, value, relation=ValueRelation.COMPLEMENTARY):
    return PairwiseValueJudgement(
        left, right, ValueJudgement(value, relation, "Explicit reviewed rationale.")
    )


class MetalquimiaMultisingularTests(unittest.TestCase):
    def setUp(self):
        self.a = member("p-a", "entity-a")
        self.b = member("p-b", "entity-b")
        self.c = member("p-c", "entity-c")

    def test_three_perspectives_create_three_pairs_without_ranking(self):
        result = assess_multisingular_network(
            [self.a, self.b, self.c],
            [
                judgement("p-a", "p-b", EssentialValue.FREEDOM),
                judgement("p-a", "p-c", EssentialValue.FREEDOM, ValueRelation.TENSION),
                judgement("p-b", "p-c", EssentialValue.WISDOM, ValueRelation.UNKNOWN),
            ],
        )
        self.assertEqual(result.pair_count, 3)
        self.assertEqual(result.perspective_ids, ("p-a", "p-b", "p-c"))
        self.assertEqual(result.aggregate_score, None)
        self.assertEqual(result.ranking, None)
        self.assertEqual(result.supplied_judgement_count, 3)
        self.assertEqual(len(result.unassessed_slots), 3)

    def test_missing_pairwise_slots_remain_explicit(self):
        result = assess_multisingular_network(
            [self.a, self.b, self.c],
            [judgement("p-a", "p-b", EssentialValue.FREEDOM)],
        )
        self.assertIn(("p-a", "p-c", "FREEDOM"), result.unassessed_slots)
        self.assertIn(("p-b", "p-c", "WISDOM"), result.unassessed_slots)

    def test_relation_counts_preserve_unknown_and_tension(self):
        result = assess_multisingular_network(
            [self.a, self.b, self.c],
            [
                judgement("p-a", "p-b", EssentialValue.FREEDOM, ValueRelation.UNKNOWN),
                judgement("p-a", "p-c", EssentialValue.FREEDOM, ValueRelation.TENSION),
            ],
        )
        counts = dict(result.relation_counts)
        self.assertEqual(counts["UNKNOWN"], 1)
        self.assertEqual(counts["TENSION"], 1)
        self.assertEqual(counts["ALIGNED"], 0)

    def test_reversed_pair_is_same_slot_and_duplicate_is_rejected(self):
        item1 = judgement("p-a", "p-b", EssentialValue.FREEDOM)
        item2 = judgement("p-b", "p-a", EssentialValue.FREEDOM)
        with self.assertRaisesRegex(ValueError, "duplicate_pairwise_value_judgement"):
            assess_multisingular_network([self.a, self.b], [item1, item2])

    def test_pair_must_belong_to_network(self):
        item = judgement("p-a", "not-in-network", EssentialValue.FREEDOM)
        with self.assertRaisesRegex(ValueError, "not_in_network"):
            assess_multisingular_network([self.a, self.b], [item])

    def test_value_must_be_declared_by_both(self):
        narrow = SingularPerspective(
            "p-narrow", "entity-narrow", "test", "context",
            frozenset({EssentialValue.LIFE}),
        )
        item = judgement("p-a", "p-narrow", EssentialValue.FREEDOM)
        with self.assertRaisesRegex(ValueError, "declared_by_both"):
            assess_multisingular_network([self.a, narrow], [item])

    def test_duplicate_entity_identity_is_rejected(self):
        duplicate = member("p-other-view", "entity-a")
        with self.assertRaisesRegex(ValueError, "duplicate_entity_identity"):
            assess_multisingular_network([self.a, duplicate], [])

    def test_network_requires_two_perspectives(self):
        with self.assertRaisesRegex(ValueError, "at_least_two"):
            assess_multisingular_network([self.a], [])

    def test_relational_observation_supports_three_or_more_participants(self):
        observation = RelationalObservation(
            "obs-1", "metaobserver-omega", ("p-a", "p-b", "p-c"),
            "VALUE_TENSION", "shared-context",
            "Participants report different interpretations of freedom.",
            ("evidence:obs-1",), NOW,
        )
        result = assess_multisingular_network(
            [self.a, self.b, self.c], [], [observation]
        )
        self.assertEqual(len(result.relational_observations), 1)
        self.assertEqual(len(result.relational_observations[0].participant_ids), 3)

    def test_observation_rejects_unknown_participant(self):
        observation = RelationalObservation(
            "obs-1", "metaobserver", ("p-a", "missing"), "CONFLICT",
            "context", "claim", ("source:1",), NOW,
        )
        with self.assertRaisesRegex(ValueError, "participant_not_in_network"):
            assess_multisingular_network([self.a, self.b], [], [observation])

    def test_observation_requires_aware_timestamp(self):
        observation = RelationalObservation(
            "obs-1", "metaobserver", ("p-a", "p-b"), "CONFLICT",
            "context", "claim", ("source:1",), datetime(2026, 12, 14),
        )
        with self.assertRaisesRegex(ValueError, "timezone_aware"):
            assess_multisingular_network([self.a, self.b], [], [observation])

    def test_pairwise_judgement_requires_correct_type(self):
        with self.assertRaisesRegex(ValueError, "judgements_must_be_pairwise_value_judgements"):
            assess_multisingular_network([self.a, self.b], [object()])

    def test_duplicate_observation_id_is_rejected(self):
        observation = RelationalObservation(
            "obs-1", "metaobserver", ("p-a", "p-b"), "CONFLICT",
            "context", "claim", ("source:1",), NOW,
        )
        with self.assertRaisesRegex(ValueError, "duplicate_relational_observation_id"):
            assess_multisingular_network(
                [self.a, self.b], [], [observation, observation]
            )


if __name__ == "__main__":
    unittest.main()
