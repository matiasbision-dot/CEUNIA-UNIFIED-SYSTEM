import unittest

from ceunia.integration.recursive_living_memory import (
    append_episode, initial_policy, observe_observation, record_feedback, train_ranking_policy,
)


def cycle():
    return {
        "schema": "ceunia.temporal-opportunity-cycle.v1",
        "cycle_id": "cycle-1",
        "cycle_sha256": "abc123",
        "past": {"source_commit": "a" * 40, "snapshot_sha256": "def456"},
        "present": {"node_count": 3, "accepted_edge_count": 1},
        "future": [
            {"proposal_id": "p1", "affinity": .9, "complementarity": .1,
             "evidence_support": .9, "cross_domain": 0, "evidence_refs": ["ref1"]},
            {"proposal_id": "p2", "affinity": .1, "complementarity": .9,
             "evidence_support": .1, "cross_domain": 1, "evidence_refs": []},
        ],
    }


class RecursiveLivingMemoryTests(unittest.TestCase):
    def test_observes_the_observation_and_its_limits(self):
        result = observe_observation(cycle())
        self.assertIn("self_observation", result)
        self.assertIn("selection_effect", result["self_observation"])
        self.assertTrue(result["observation_hash"])

    def test_episode_append_is_immutable_and_deterministic(self):
        source = cycle()
        first = append_episode(None, source, observed_at_utc="2026-12-20T04:00:00Z")
        second = append_episode(None, source, observed_at_utc="2026-12-20T04:00:00Z")
        self.assertEqual(first, second)
        self.assertEqual(source["future"][0]["proposal_id"], "p1")
        self.assertEqual(len(first["episodes"]), 1)

    def test_human_feedback_is_bound_to_stored_proposals(self):
        memory = append_episode(None, cycle(), observed_at_utc="2026-12-20T04:00:00Z")
        episode_id = memory["episodes"][0]["episode_id"]
        labeled = record_feedback(
            memory, episode_id=episode_id,
            labels={"p1": "useful", "p2": "not_useful"},
            reviewed_at_utc="2026-12-20T05:00:00Z", reviewer="human-reviewer-1",
        )
        self.assertEqual(labeled["episodes"][0]["feedback"]["labels"]["p1"], "useful")
        self.assertEqual(memory["episodes"][0]["feedback"], {})
        self.assertEqual(len(labeled["episodes"][0]["proposals"]), 2)

    def test_memory_tampering_is_rejected(self):
        import copy
        import pytest
        memory = append_episode(None, cycle(), observed_at_utc="2026-12-20T04:00:00Z")
        tampered = copy.deepcopy(memory)
        tampered["episodes"][0]["cycle_id"] = "altered"
        with pytest.raises(ValueError, match="memory_integrity_check_failed"):
            record_feedback(
                tampered, episode_id=memory["episodes"][0]["episode_id"],
                labels={"p1": "useful"}, reviewed_at_utc="2026-12-20T05:00:00Z",
                reviewer="human-reviewer-1",
            )

    def test_feedback_cannot_be_silently_overwritten(self):
        import pytest
        memory = append_episode(None, cycle(), observed_at_utc="2026-12-20T04:00:00Z")
        episode_id = memory["episodes"][0]["episode_id"]
        labeled = record_feedback(
            memory, episode_id=episode_id, labels={"p1": "useful"},
            reviewed_at_utc="2026-12-20T05:00:00Z", reviewer="human-reviewer-1",
        )
        with pytest.raises(ValueError, match="feedback_already_recorded"):
            record_feedback(
                labeled, episode_id=episode_id, labels={"p1": "not_useful"},
                reviewed_at_utc="2026-12-20T06:00:00Z", reviewer="human-reviewer-2",
            )

    def test_training_requires_minimum_human_labels(self):
        policy = initial_policy()
        episode = {"feedback": {"labels": {"p1": "useful"}}, "proposals": cycle()["future"]}
        result = train_ranking_policy(policy, [episode], min_each_class=2)
        self.assertEqual(result["training_status"], "INSUFFICIENT_LABELED_EVIDENCE")
        self.assertEqual(result["version"], policy["version"])

    def test_training_updates_bounded_normalized_policy(self):
        policy = initial_policy()
        proposals = cycle()["future"]
        episodes = [
            {"feedback": {"labels": {"p1": "useful", "p2": "not_useful"}}, "proposals": proposals},
            {"feedback": {"labels": {"p1": "useful", "p2": "not_useful"}}, "proposals": proposals},
        ]
        result = train_ranking_policy(policy, episodes, min_each_class=2)
        self.assertEqual(result["training_status"], "UPDATED")
        self.assertEqual(result["version"], 2)
        self.assertAlmostEqual(sum(result["weights"].values()), 1.0)
        self.assertTrue(all(0 <= value <= 1 for value in result["weights"].values()))
        self.assertTrue(result["policy_hash"])

    def test_unknown_labels_do_not_train(self):
        policy = initial_policy()
        episode = {"feedback": {"labels": {"p1": "unknown"}}, "proposals": cycle()["future"]}
        result = train_ranking_policy(policy, [episode], min_each_class=1)
        self.assertEqual(result["training_status"], "INSUFFICIENT_LABELED_EVIDENCE")


if __name__ == "__main__":
    unittest.main()
