import unittest
from datetime import datetime, timedelta, timezone

from ceunia_integrations.adapters.nvidia_nim_provider import NvidiaNimProviderAdapter
from ceunia_integrations.contracts import (
    AdapterRegistry, AuthorizationGrant, Environment, ExecutionRequest,
    IntegrationDomain, Provider, ResultStatus,
)
from ceunia_integrations.cost_controls import BudgetPolicy


class FakeNimClient:
    def __init__(self):
        self.health_calls = 0
        self.inference_calls = 0
        self.response = {
            "id": "nim-response-001",
            "model": "test-model",
            "choices": [{"message": {"role": "assistant", "content": "ok"}}],
            "usage": {"total_tokens": 3},
        }

    def healthcheck(self):
        self.health_calls += 1
        return True

    def chat_completions(self, *, model, messages, max_tokens=512):
        self.inference_calls += 1
        return dict(self.response)


def make_grant(*, scopes=("nvidia.nim.invoke", "nvidia.nim.health"), expires=None):
    return AuthorizationGrant(
        provider=Provider.NVIDIA,
        tenant_id="tenant-test",
        scopes=frozenset(scopes),
        environment=Environment.SANDBOX,
        expires_at=expires or datetime.now(timezone.utc) + timedelta(hours=1),
        domain=IntegrationDomain.CEUNIA_PLATFORM,
        product_id="ceunia-platform",
        purpose="sandbox-evaluation",
        credential_reference="secret://nvidia/test",
    )


def make_request(operation="nim.inference", *, confirmed=True, payload=None):
    return ExecutionRequest(
        provider=Provider.NVIDIA,
        operation=operation,
        tenant_id="tenant-test",
        environment=Environment.SANDBOX,
        domain=IntegrationDomain.CEUNIA_PLATFORM,
        product_id="ceunia-platform",
        purpose="sandbox-evaluation",
        payload=payload or {
            "model": "test-model",
            "messages": [{"role": "user", "content": "ping"}],
            "max_tokens": 32,
            "estimated_cost_usd": "0.01",
        },
        user_confirmed=confirmed,
    )


class NvidiaNimProviderAdapterTests(unittest.TestCase):
    def setUp(self):
        self.client = FakeNimClient()
        self.adapter = NvidiaNimProviderAdapter(
            self.client,
            budget_policy=BudgetPolicy(
                monthly_limit_usd="1.00",
                spent_this_month_usd="0",
                paid_operations_enabled=True,
                require_per_operation_confirmation=True,
            ),
        )

    def test_registers_under_provider_neutral_registry(self):
        registry = AdapterRegistry()
        registry.register(self.adapter)
        self.assertIs(registry.get(Provider.NVIDIA), self.adapter)
        self.assertEqual(registry.configured_providers(), (Provider.NVIDIA,))

    def test_manifest_is_sandbox_only_and_inference_requires_confirmation(self):
        self.assertEqual(self.adapter.manifest.environments, (Environment.SANDBOX,))
        inference = self.adapter.manifest.operation("nim.inference")
        self.assertIsNotNone(inference)
        self.assertTrue(inference.external_effects)

    def test_healthcheck_method_is_local_and_does_not_contact_provider(self):
        self.assertTrue(self.adapter.healthcheck())
        self.assertEqual(self.client.health_calls, 0)

    def test_remote_healthcheck_requires_scoped_grant(self):
        request = make_request("nim.health", payload={})
        result = self.adapter.execute(request, make_grant(scopes=("nvidia.nim.health",)))
        self.assertEqual(result.status, ResultStatus.SUCCEEDED)
        self.assertEqual(self.client.health_calls, 1)

    def test_inference_returns_provider_output_without_persisting_it(self):
        result = self.adapter.execute(make_request(), make_grant())
        self.assertEqual(result.status, ResultStatus.SUCCEEDED)
        self.assertEqual(result.output["id"], "nim-response-001")
        self.assertEqual(result.provider_reference, "nim-response-001")
        self.assertEqual(self.client.inference_calls, 1)

    def test_inference_requires_explicit_confirmation(self):
        with self.assertRaisesRegex(PermissionError, "explicit_confirmation_required"):
            self.adapter.execute(make_request(confirmed=False), make_grant())
        self.assertEqual(self.client.inference_calls, 0)

    def test_default_budget_blocks_paid_inference(self):
        adapter = NvidiaNimProviderAdapter(self.client)
        with self.assertRaisesRegex(PermissionError, "paid_operations_disabled_by_default"):
            adapter.execute(make_request(), make_grant())
        self.assertEqual(self.client.inference_calls, 0)

    def test_inference_requires_cost_estimate(self):
        payload = {"model": "test-model", "messages": [{"role": "user", "content": "ping"}]}
        with self.assertRaises(PermissionError):
            self.adapter.execute(make_request(payload=payload), make_grant())
        self.assertEqual(self.client.inference_calls, 0)

    def test_zero_cost_estimate_cannot_bypass_paid_inference_budget(self):
        payload = {
            "model": "test-model",
            "messages": [{"role": "user", "content": "ping"}],
            "max_tokens": 32,
            "estimated_cost_usd": "0",
        }
        with self.assertRaisesRegex(PermissionError, "positive_cost_estimate_required"):
            self.adapter.execute(make_request(payload=payload), make_grant())
        self.assertEqual(self.client.inference_calls, 0)

    def test_monthly_budget_limit_blocks_request(self):
        adapter = NvidiaNimProviderAdapter(
            self.client,
            budget_policy=BudgetPolicy(
                monthly_limit_usd="0.005",
                spent_this_month_usd="0",
                paid_operations_enabled=True,
                require_per_operation_confirmation=True,
            ),
        )
        with self.assertRaisesRegex(PermissionError, "monthly_budget_would_be_exceeded"):
            adapter.execute(make_request(), make_grant())
        self.assertEqual(self.client.inference_calls, 0)

    def test_expired_or_wrong_scope_grant_fails_before_network(self):
        with self.assertRaisesRegex(PermissionError, "grant_expired"):
            self.adapter.execute(
                make_request(),
                make_grant(expires=datetime.now(timezone.utc) - timedelta(seconds=1)),
            )
        with self.assertRaisesRegex(PermissionError, "insufficient_scope"):
            self.adapter.execute(make_request(), make_grant(scopes=("nvidia.nim.health",)))
        self.assertEqual(self.client.inference_calls, 0)

    def test_local_revoke_blocks_exact_grant_without_claiming_upstream_revocation(self):
        grant = make_grant()
        self.adapter.revoke(grant)
        with self.assertRaisesRegex(PermissionError, "grant_revoked_locally"):
            self.adapter.execute(make_request(), grant)
        self.assertEqual(self.client.inference_calls, 0)

    def test_normalize_event_hashes_payload_and_does_not_return_raw_payload(self):
        event = self.adapter.normalize_event({
            "tenant_id": "tenant-test",
            "domain": IntegrationDomain.CEUNIA_PLATFORM,
            "product_id": "ceunia-platform",
            "purpose": "sandbox-evaluation",
            "resource_type": "model_response",
            "event_type": "nim.inference.completed",
            "occurred_at": datetime.now(timezone.utc),
            "correlation_id": "trace-001",
            "schema_version": "1.0",
            "source_reference": "nim-response-001",
            "payload": {"prompt": "private input", "completion": "private output"},
            "sensitivity": "confidential",
        })
        self.assertEqual(event.provider, Provider.NVIDIA)
        self.assertEqual(len(event.payload_hash), 64)
        self.assertFalse(hasattr(event, "payload"))
        self.assertEqual(event.sensitivity, "confidential")

    def test_normalize_event_rejects_naive_timestamps(self):
        with self.assertRaisesRegex(ValueError, "timezone_aware"):
            self.adapter.normalize_event({
                "tenant_id": "tenant-test",
                "domain": IntegrationDomain.CEUNIA_PLATFORM,
                "product_id": "ceunia-platform",
                "purpose": "sandbox-evaluation",
                "resource_type": "model_response",
                "event_type": "nim.inference.completed",
                "occurred_at": "2026-12-16T12:00:00",
                "correlation_id": "trace-001",
                "schema_version": "1.0",
                "source_reference": "nim-response-001",
                "payload": {},
            })


if __name__ == "__main__":
    unittest.main()
