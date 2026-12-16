import unittest

from ceunia_mcp.provider_ranking import rank_providers


class ProviderRankingTests(unittest.TestCase):
    def setUp(self):
        self.candidates = [
            {"provider_id": "provider-a", "capabilities": ["summarize"], "estimated_cost_usd": 0.02, "estimated_latency_ms": 800, "quality_score": 0.92, "risk_score": 0.1},
            {"provider_id": "provider-b", "capabilities": ["summarize"], "estimated_cost_usd": 0.01, "estimated_latency_ms": 500, "quality_score": 0.82, "risk_score": 0.15},
            {"provider_id": "provider-c", "capabilities": ["translate"], "estimated_cost_usd": 0.001, "estimated_latency_ms": 100, "quality_score": 0.99, "risk_score": 0.01},
        ]

    def test_ranks_only_eligible_providers_and_never_executes(self):
        result = rank_providers(task_id="t1", capability="summarize", candidates=self.candidates, max_cost_usd=0.05, max_latency_ms=2000)
        self.assertEqual(result["status"], "AWAITING_PUNTO_ALBEDRIO")
        self.assertEqual(len(result["ranking"]), 2)
        self.assertEqual(result["excluded"][0]["reason"], "capability_not_supported")
        self.assertFalse(result["execution_authorized"])
        self.assertFalse(result["external_execution_performed"])

    def test_unknown_estimates_fail_closed(self):
        candidates = [{"provider_id": "unknown", "capabilities": ["summarize"]}]
        result = rank_providers(task_id="t2", capability="summarize", candidates=candidates, max_cost_usd=1, max_latency_ms=1000)
        self.assertEqual(result["status"], "NO_ELIGIBLE_PROVIDER")
        self.assertIn("missing_estimate", result["excluded"][0]["reason"])

    def test_limits_exclude_over_budget_or_risky_candidates(self):
        result = rank_providers(task_id="t3", capability="summarize", candidates=self.candidates, max_cost_usd=0.015, max_latency_ms=2000, max_risk=0.12)
        self.assertEqual(result["recommended_provider"], "provider-b")
        self.assertFalse(result["excluded"][0]["eligible"])

    def test_invalid_numeric_and_duplicate_provider_rejected(self):
        bad = [{"provider_id": "x", "capabilities": ["summarize"], "estimated_cost_usd": float("nan"), "estimated_latency_ms": 1, "quality_score": 0.5, "risk_score": 0.1}]
        with self.assertRaisesRegex(ValueError, "estimated_cost_usd_out_of_range"):
            rank_providers(task_id="t4", capability="summarize", candidates=bad, max_cost_usd=1, max_latency_ms=100)
        with self.assertRaisesRegex(ValueError, "duplicate_provider_id"):
            rank_providers(task_id="t5", capability="summarize", candidates=self.candidates[:1] * 2, max_cost_usd=1, max_latency_ms=1000)


if __name__ == "__main__":
    unittest.main()
