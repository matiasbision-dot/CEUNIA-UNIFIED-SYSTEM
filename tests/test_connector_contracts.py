import unittest
from datetime import datetime, timedelta, timezone

from ceunia_integrations import (
    AuthorizationGrant, Environment, EventEnvelope, ExecutionRequest,
    Provider, PROVIDER_MANIFESTS, build_default_registry, validate_execution,
)


class ConnectorManifestTests(unittest.TestCase):
    def test_four_priority_providers_are_declared(self):
        self.assertEqual(set(PROVIDER_MANIFESTS), {
            Provider.GITHUB, Provider.OPENAI, Provider.MICROSOFT, Provider.MERCADO_PAGO
        })

    def test_manifests_are_not_live_adapters(self):
        registry = build_default_registry()
        self.assertEqual(registry.configured_providers(), ())

    def test_each_provider_has_operations(self):
        for manifest in PROVIDER_MANIFESTS.values():
            self.assertTrue(manifest.operations)
            self.assertEqual(manifest.implementation_status, "specification_only")


class AuthorizationContractTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)
        self.manifest = PROVIDER_MANIFESTS[Provider.MERCADO_PAGO]
        self.grant = AuthorizationGrant(
            provider=Provider.MERCADO_PAGO,
            tenant_id="tenant-test",
            scopes=frozenset({"mercadopago.checkout.create"}),
            environment=Environment.SANDBOX,
            expires_at=self.now + timedelta(hours=1),
        )

    def request(self, **overrides):
        values = dict(
            provider=Provider.MERCADO_PAGO,
            operation="checkout.create",
            tenant_id="tenant-test",
            environment=Environment.SANDBOX,
            payload={"order_ref": "test-order-001"},
            idempotency_key="idem-test-001",
            user_confirmed=True,
        )
        values.update(overrides)
        return ExecutionRequest(**values)

    def test_checkout_requires_explicit_confirmation(self):
        with self.assertRaisesRegex(PermissionError, "explicit_confirmation_required"):
            validate_execution(self.request(user_confirmed=False), self.manifest, self.grant, now=self.now)

    def test_checkout_requires_idempotency_key(self):
        with self.assertRaisesRegex(PermissionError, "idempotency_key_required"):
            validate_execution(self.request(idempotency_key=None), self.manifest, self.grant, now=self.now)

    def test_checkout_passes_only_with_matching_scope_tenant_and_environment(self):
        validate_execution(self.request(), self.manifest, self.grant, now=self.now)

    def test_wrong_tenant_fails_closed(self):
        with self.assertRaisesRegex(PermissionError, "tenant_mismatch"):
            validate_execution(self.request(tenant_id="other-tenant"), self.manifest, self.grant, now=self.now)

    def test_expired_grant_fails_closed(self):
        expired = AuthorizationGrant(
            provider=Provider.MERCADO_PAGO,
            tenant_id="tenant-test",
            scopes=frozenset({"mercadopago.checkout.create"}),
            environment=Environment.SANDBOX,
            expires_at=self.now - timedelta(seconds=1),
        )
        with self.assertRaisesRegex(PermissionError, "grant_expired"):
            validate_execution(self.request(), self.manifest, expired, now=self.now)


class EventEnvelopeTests(unittest.TestCase):
    def test_event_requires_timezone_and_provenance_fields(self):
        now = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)
        event = EventEnvelope(
            event_id="evt-1", provider=Provider.GITHUB, tenant_id="tenant-1",
            resource_type="pull_request", event_type="opened", occurred_at=now,
            received_at=now, correlation_id="corr-1", schema_version="1.0",
            source_reference="github:pr:1", payload_hash="sha256:abc",
        )
        self.assertEqual(event.schema_version, "1.0")
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            EventEnvelope(
                event_id="evt-2", provider=Provider.GITHUB, tenant_id="tenant-1",
                resource_type="pull_request", event_type="opened",
                occurred_at=datetime(2026, 12, 15), received_at=now,
                correlation_id="corr-2", schema_version="1.0",
                source_reference="github:pr:2", payload_hash="sha256:def",
            )


if __name__ == "__main__":
    unittest.main()
