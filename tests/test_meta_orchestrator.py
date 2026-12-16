import unittest
from ceunia_integrations.meta_orchestrator import ProviderResult, TaskRequest, evaluate_candidates, execute_approved


class FakeAdapter:
    def __init__(self, provider_id, cost, latency, caps=("text",)):
        self.provider_id, self.cost, self.latency, self.caps = provider_id, cost, latency, caps
        self.calls = 0

    def capabilities(self):
        return self.caps

    def estimate(self, request):
        return {"cost_usd": self.cost, "latency_ms": self.latency}

    def invoke(self, request):
        self.calls += 1
        return ProviderResult(self.provider_id, "fake-model", {"ok": True}, self.latency, self.cost, {"input_tokens": 10})


class OrchestratorTests(unittest.TestCase):
    def setUp(self):
        self.request = TaskRequest("task-001", "text", {"prompt": "hello"}, 0.05, 1000)
        self.fast = FakeAdapter("provider-fast", 0.02, 300)
        self.cheaper = FakeAdapter("provider-cheap", 0.01, 700)
        self.adapters = [self.fast, self.cheaper]

    def test_selects_lowest_estimated_cost(self):
        decision = evaluate_candidates(self.request, self.adapters)
        self.assertEqual(decision.selected_provider, "provider-cheap")
        self.assertEqual(decision.status, "AWAITING_PUNTO_ALBEDRIO")
        self.assertEqual(self.fast.calls + self.cheaper.calls, 0)

    def test_does_not_execute_without_approval(self):
        decision = evaluate_candidates(self.request, self.adapters)
        result, trace = execute_approved(self.request, decision, self.adapters, approved=False)
        self.assertIsNone(result)
        self.assertIsNone(trace)
        self.assertEqual(self.fast.calls + self.cheaper.calls, 0)

    def test_approved_execution_emits_trace(self):
        decision = evaluate_candidates(self.request, self.adapters)
        result, trace = execute_approved(self.request, decision, self.adapters, approved=True)
        self.assertEqual(result.provider_id, "provider-cheap")
        self.assertEqual(trace.schema_version, "ceunia.trace.v1")
        self.assertEqual(len(trace.payload_sha256), 64)
        self.assertEqual(self.cheaper.calls, 1)

    def test_rejects_cost_over_limit(self):
        request = TaskRequest("task-002", "text", {}, 0.005, 1000)
        decision = evaluate_candidates(request, self.adapters)
        self.assertEqual(decision.status, "NO_ELIGIBLE_PROVIDER")


if __name__ == "__main__":
    unittest.main()
