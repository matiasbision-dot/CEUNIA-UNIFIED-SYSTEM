import unittest
from datetime import datetime, timedelta, timezone, tzinfo
from decimal import Decimal

from ceunia_integrations import (
    AuthorizationGrant, Environment, EventEnvelope, ExecutionRequest,
    IntegrationDomain, Provider, PROVIDER_MANIFESTS, build_default_registry,
    validate_execution,
)
from ceunia_integrations.cost_controls import (
    BudgetPolicy, CostDecision, evaluate_cost, validate_budgeted_execution,
)


class NullOffsetTZ(tzinfo):
    def utcoffset(self, dt):
        return None

    def dst(self, dt):
        return None


class ConnectorManifestTests(unittest.TestCase):
    def test_four_priority_providers_are_declared(self):
        self.assertTrue({
            Provider.GITHUB, Provider.OPENAI, Provider.MICROSOFT, Provider.MERCADO_PAGO
        }.issubset(set(PROVIDER_MANIFESTS)))

    def test_manifests_are_not_live_adapters(self):
        self.assertEqual(build_default_registry().configured_providers(), ())

    def test_each_provider_has_operations(self):
        for manifest in PROVIDER_MANIFESTS.values():
            self.assertTrue(manifest.operations)
            self.assertEqual(manifest.implementation_status, "specification_only")


class AuthorizationContractTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)
        self.manifest = PROVIDER_MANIFESTS[Provider.MERCADO_PAGO]
        self.grant = AuthorizationGrant(
            provider=Provider.MERCADO_PAGO, tenant_id="tenant-test",
            scopes=frozenset({"mercadopago.checkout.create"}),
            environment=Environment.SANDBOX, expires_at=self.now + timedelta(hours=1),
            domain=IntegrationDomain.ONECLICK, product_id="oneclick-app", purpose="checkout",
        )

    def request(self, **overrides):
        values = dict(
            provider=Provider.MERCADO_PAGO, operation="checkout.create",
            tenant_id="tenant-test", environment=Environment.SANDBOX,
            domain=IntegrationDomain.ONECLICK, product_id="oneclick-app",
            purpose="checkout", payload={"order_ref": "test-order-001"},
            idempotency_key="idem-test-001", user_confirmed=True,
        )
        values.update(overrides)
        return ExecutionRequest(**values)

    def test_checkout_requires_explicit_confirmation(self):
        with self.assertRaisesRegex(PermissionError, "explicit_confirmation_required"):
            validate_execution(self.request(user_confirmed=False), self.manifest, self.grant, now=self.now)

    def test_checkout_requires_idempotency_key(self):
        with self.assertRaisesRegex(PermissionError, "idempotency_key_required"):
            validate_execution(self.request(idempotency_key=None), self.manifest, self.grant, now=self.now)

    def test_checkout_passes_with_matching_domain_product_and_purpose(self):
        validate_execution(self.request(), self.manifest, self.grant, now=self.now)

    def test_payment_operation_is_denied_in_ceunia_platform_domain(self):
        grant = AuthorizationGrant(
            provider=Provider.MERCADO_PAGO, tenant_id="tenant-test",
            scopes=frozenset({"mercadopago.checkout.create"}),
            environment=Environment.SANDBOX, expires_at=self.now + timedelta(hours=1),
            domain=IntegrationDomain.CEUNIA_PLATFORM, product_id="ceunia-core", purpose="checkout",
        )
        request = self.request(domain=IntegrationDomain.CEUNIA_PLATFORM, product_id="ceunia-core")
        with self.assertRaisesRegex(PermissionError, "operation_not_allowed_for_domain"):
            validate_execution(request, self.manifest, grant, now=self.now)

    def test_github_operation_is_denied_in_oneclick_domain(self):
        manifest = PROVIDER_MANIFESTS[Provider.GITHUB]
        grant = AuthorizationGrant(
            provider=Provider.GITHUB, tenant_id="tenant-test",
            scopes=frozenset({"github.repository.read"}), environment=Environment.STAGING,
            expires_at=self.now + timedelta(hours=1), domain=IntegrationDomain.ONECLICK,
            product_id="oneclick-app", purpose="repository-read",
        )
        request = ExecutionRequest(
            provider=Provider.GITHUB, operation="repository.read", tenant_id="tenant-test",
            environment=Environment.STAGING, domain=IntegrationDomain.ONECLICK,
            product_id="oneclick-app", purpose="repository-read",
        )
        with self.assertRaisesRegex(PermissionError, "operation_not_allowed_for_domain"):
            validate_execution(request, manifest, grant, now=self.now)

    def test_grant_domain_must_be_enum_not_raw_string(self):
        malformed = AuthorizationGrant(
            provider=self.grant.provider, tenant_id=self.grant.tenant_id,
            scopes=self.grant.scopes, environment=self.grant.environment,
            expires_at=self.grant.expires_at, domain="oneclick",
            product_id=self.grant.product_id, purpose=self.grant.purpose,
        )
        with self.assertRaisesRegex(PermissionError, "invalid_grant_domain"):
            validate_execution(self.request(), self.manifest, malformed, now=self.now)

    def test_grant_expiration_requires_real_utc_offset(self):
        malformed = AuthorizationGrant(
            provider=self.grant.provider, tenant_id=self.grant.tenant_id,
            scopes=self.grant.scopes, environment=self.grant.environment,
            expires_at=datetime(2026, 12, 15, 13, 0, tzinfo=NullOffsetTZ()),
            domain=self.grant.domain, product_id=self.grant.product_id, purpose=self.grant.purpose,
        )
        with self.assertRaisesRegex(PermissionError, "invalid_grant_expiration"):
            validate_execution(self.request(), self.manifest, malformed, now=self.now)

    def test_validation_clock_requires_real_utc_offset(self):
        with self.assertRaisesRegex(PermissionError, "invalid_validation_timestamp"):
            validate_execution(
                self.request(), self.manifest, self.grant,
                now=datetime(2026, 12, 15, 12, 0, tzinfo=NullOffsetTZ()),
            )

    def test_cross_domain_reuse_fails_closed(self):
        with self.assertRaisesRegex(PermissionError, "domain_mismatch"):
            validate_execution(self.request(domain=IntegrationDomain.CEUNIA_PLATFORM), self.manifest, self.grant, now=self.now)

    def test_cross_product_reuse_fails_closed(self):
        with self.assertRaisesRegex(PermissionError, "product_mismatch"):
            validate_execution(self.request(product_id="ceunia-core"), self.manifest, self.grant, now=self.now)

    def test_cross_purpose_reuse_fails_closed(self):
        with self.assertRaisesRegex(PermissionError, "purpose_mismatch"):
            validate_execution(self.request(purpose="refund"), self.manifest, self.grant, now=self.now)

    def test_wrong_tenant_fails_closed(self):
        with self.assertRaisesRegex(PermissionError, "tenant_mismatch"):
            validate_execution(self.request(tenant_id="other-tenant"), self.manifest, self.grant, now=self.now)

    def test_expired_grant_fails_closed(self):
        expired = AuthorizationGrant(
            provider=Provider.MERCADO_PAGO, tenant_id="tenant-test",
            scopes=frozenset({"mercadopago.checkout.create"}), environment=Environment.SANDBOX,
            expires_at=self.now - timedelta(seconds=1), domain=IntegrationDomain.ONECLICK,
            product_id="oneclick-app", purpose="checkout",
        )
        with self.assertRaisesRegex(PermissionError, "grant_expired"):
            validate_execution(self.request(), self.manifest, expired, now=self.now)

    def test_request_provider_must_be_enum(self):
        with self.assertRaisesRegex(PermissionError, "invalid_provider_type"):
            validate_execution(self.request(provider="mercado_pago"), self.manifest, self.grant, now=self.now)

    def test_grant_provider_must_be_enum(self):
        malformed = AuthorizationGrant(
            provider="mercado_pago", tenant_id=self.grant.tenant_id, scopes=self.grant.scopes,
            environment=self.grant.environment, expires_at=self.grant.expires_at,
            domain=self.grant.domain, product_id=self.grant.product_id, purpose=self.grant.purpose,
        )
        with self.assertRaisesRegex(PermissionError, "invalid_provider_type"):
            validate_execution(self.request(), self.manifest, malformed, now=self.now)

    def test_environment_values_must_be_enum(self):
        with self.assertRaisesRegex(PermissionError, "invalid_environment_type"):
            validate_execution(self.request(environment="sandbox"), self.manifest, self.grant, now=self.now)

    def test_grant_scopes_must_be_a_valid_collection(self):
        malformed = AuthorizationGrant(
            provider=self.grant.provider, tenant_id=self.grant.tenant_id,
            scopes="mercadopago.checkout.create", environment=self.grant.environment,
            expires_at=self.grant.expires_at, domain=self.grant.domain,
            product_id=self.grant.product_id, purpose=self.grant.purpose,
        )
        with self.assertRaisesRegex(PermissionError, "invalid_grant_scopes"):
            validate_execution(self.request(), self.manifest, malformed, now=self.now)

    def test_confirmation_must_be_boolean(self):
        with self.assertRaisesRegex(PermissionError, "invalid_confirmation_type"):
            validate_execution(self.request(user_confirmed="yes"), self.manifest, self.grant, now=self.now)


class BudgetControlTests(unittest.TestCase):
    def test_default_policy_blocks_paid_usage(self):
        self.assertEqual(evaluate_cost(BudgetPolicy(), "0.01", user_confirmed=True).decision, CostDecision.BLOCK_PAID_DISABLED)

    def test_zero_cost_operation_is_allowed(self):
        self.assertEqual(evaluate_cost(BudgetPolicy(), "0").decision, CostDecision.ALLOW_FREE)

    def test_paid_usage_requires_confirmation(self):
        policy = BudgetPolicy(monthly_limit_usd=Decimal("10"), paid_operations_enabled=True)
        self.assertEqual(evaluate_cost(policy, "1.25").decision, CostDecision.BLOCK_CONFIRMATION_REQUIRED)

    def test_operation_cannot_exceed_monthly_limit(self):
        policy = BudgetPolicy(monthly_limit_usd=Decimal("10"), spent_this_month_usd=Decimal("9.50"), paid_operations_enabled=True)
        self.assertEqual(evaluate_cost(policy, "0.51", user_confirmed=True).decision, CostDecision.BLOCK_BUDGET_EXCEEDED)

    def test_budget_gate_is_composed_with_authorization_gate(self):
        now = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)
        manifest = PROVIDER_MANIFESTS[Provider.MERCADO_PAGO]
        grant = AuthorizationGrant(
            provider=Provider.MERCADO_PAGO, tenant_id="tenant-test",
            scopes=frozenset({"mercadopago.checkout.create"}), environment=Environment.SANDBOX,
            expires_at=now + timedelta(hours=1), domain=IntegrationDomain.ONECLICK,
            product_id="oneclick-app", purpose="checkout",
        )
        request = ExecutionRequest(
            provider=Provider.MERCADO_PAGO, operation="checkout.create", tenant_id="tenant-test",
            environment=Environment.SANDBOX, domain=IntegrationDomain.ONECLICK,
            product_id="oneclick-app", purpose="checkout", idempotency_key="idem-1", user_confirmed=True,
        )
        with self.assertRaisesRegex(PermissionError, "paid_operations_disabled_by_default"):
            validate_budgeted_execution(request, manifest, grant, BudgetPolicy(), "0.50", now=now)
        result = validate_budgeted_execution(request, manifest, grant, BudgetPolicy(), "0", now=now)
        self.assertEqual(result.decision, CostDecision.ALLOW_FREE)


class EventEnvelopeTests(unittest.TestCase):
    def test_event_requires_domain_product_purpose_and_timezone(self):
        now = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)
        base = dict(
            event_id="evt-1", provider=Provider.GITHUB, tenant_id="tenant-1",
            domain=IntegrationDomain.CEUNIA_PLATFORM, product_id="ceunia-core",
            purpose="repository-audit", resource_type="pull_request", event_type="opened",
            occurred_at=now, received_at=now, correlation_id="corr-1",
            schema_version="1.0", source_reference="github:pr:1", payload_hash="sha256:abc",
        )
        self.assertEqual(EventEnvelope(**base).domain, IntegrationDomain.CEUNIA_PLATFORM)
        with self.assertRaisesRegex(ValueError, "invalid integration domain"):
            EventEnvelope(**dict(base, event_id="evt-invalid", domain="oneclick"))
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            EventEnvelope(**dict(base, event_id="evt-2", occurred_at=datetime(2026, 12, 15)))
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            EventEnvelope(**dict(base, event_id="evt-3", received_at=datetime(2026, 12, 15, 12, 0, tzinfo=NullOffsetTZ())))
        with self.assertRaisesRegex(ValueError, "invalid event provider"):
            EventEnvelope(**dict(base, event_id="evt-4", provider="github"))


if __name__ == "__main__":
    unittest.main()
