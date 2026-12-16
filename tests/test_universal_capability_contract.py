import unittest

from ceunia.integration.universal_capability_contract import (
    Capability, PARecommendation, Task, evaluate_candidate, recommend_route,
)


class UniversalCapabilityContractTests(unittest.TestCase):
    def setUp(self):
        self.task = Task(
            task_id="research-001",
            domain="research",
            required_skills=frozenset({"search", "synthesis"}),
            required_scope="read_public_sources",
            max_cost_units=5,
            max_latency_ms=5000,
        )
        self.good = Capability(
            capability_id="researcher-a",
            provider_id="provider-a",
            domains=frozenset({"research"}),
            skills=frozenset({"search", "synthesis"}),
            quality=0.9,
            reliability=0.9,
            cost_units=1,
            latency_ms=1000,
            evidence_count=20,
            authorized_scopes=frozenset({"read_public_sources"}),
        )

    def test_eligible_candidate_has_transparent_score(self):
        result = evaluate_candidate(self.task, self.good)
        self.assertTrue(result.eligible)
        self.assertIsNotNone(result.score)
        self.assertGreaterEqual(result.score, 0.0)
        self.assertLessEqual(result.score, 1.0)

    def test_missing_scope_is_rejected(self):
        restricted = Capability(
            capability_id="restricted",
            provider_id="provider-b",
            domains=frozenset({"research"}),
            skills=frozenset({"search", "synthesis"}),
            quality=1.0,
            reliability=1.0,
            cost_units=0,
            latency_ms=10,
            evidence_count=100,
        )
        result = evaluate_candidate(self.task, restricted)
        self.assertFalse(result.eligible)
        self.assertIn("scope_not_authorized", result.reasons)

    def test_recommendation_never_authorizes_execution(self):
        result = recommend_route(self.task, [self.good])
        self.assertEqual(result.recommendation, PARecommendation.CONTINUE)
        self.assertEqual(result.selected_capability_id, "researcher-a")
        self.assertFalse(result.execution_authorized)

    def test_no_evidence_means_transform_not_continue(self):
        unproven = Capability(
            capability_id="new-model",
            provider_id="provider-c",
            domains=frozenset({"research"}),
            skills=frozenset({"search", "synthesis"}),
            quality=0.95,
            reliability=0.95,
            cost_units=1,
            latency_ms=1000,
            evidence_count=0,
            authorized_scopes=frozenset({"read_public_sources"}),
        )
        result = recommend_route(self.task, [unproven])
        self.assertEqual(result.recommendation, PARecommendation.TRANSFORM)
        self.assertIsNone(result.selected_capability_id)
        self.assertFalse(result.execution_authorized)

    def test_no_eligible_candidate_means_wait(self):
        result = recommend_route(self.task, [])
        self.assertEqual(result.recommendation, PARecommendation.WAIT)
        self.assertIsNone(result.selected_capability_id)


    def test_generator_candidates_are_materialized_once(self):
        result = recommend_route(self.task, (item for item in [self.good]))
        self.assertEqual(result.selected_capability_id, "researcher-a")
        self.assertEqual(result.recommendation, PARecommendation.CONTINUE)

    def test_duplicate_capability_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate_capability_id"):
            recommend_route(self.task, [self.good, self.good])


if __name__ == "__main__":
    unittest.main()
