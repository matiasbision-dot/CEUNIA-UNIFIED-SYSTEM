import unittest

from ceunia_integrations.contracts import Provider
from ceunia_integrations.registry import PROVIDER_MANIFESTS, build_default_registry


class FederatedProviderCatalogueTests(unittest.TestCase):
    def test_catalogue_covers_all_declared_providers(self):
        self.assertEqual(set(PROVIDER_MANIFESTS), set(Provider))

    def test_requested_providers_are_declared(self):
        expected = {
            Provider.OPENAI, Provider.MICROSOFT, Provider.NVIDIA,
            Provider.ANTHROPIC, Provider.DEEPSEEK, Provider.GOOGLE,
            Provider.AWS, Provider.GITHUB, Provider.MERCADO_PAGO,
        }
        self.assertTrue(expected.issubset(set(PROVIDER_MANIFESTS)))

    def test_provider_manifests_have_unique_operations_and_https_docs(self):
        for provider, manifest in PROVIDER_MANIFESTS.items():
            with self.subTest(provider=provider):
                self.assertEqual(manifest.provider, provider)
                self.assertTrue(manifest.documentation_url.startswith("https://"))
                operations = [item.operation for item in manifest.operations]
                self.assertEqual(len(operations), len(set(operations)))
                self.assertTrue(operations)

    def test_high_impact_operations_are_explicitly_marked(self):
        self.assertTrue(PROVIDER_MANIFESTS[Provider.MICROSOFT].operation("graph.write").external_effects)
        self.assertTrue(PROVIDER_MANIFESTS[Provider.MERCADO_PAGO].operation("checkout.create").external_effects)
        self.assertTrue(PROVIDER_MANIFESTS[Provider.MERCADO_PAGO].operation("refund.create").idempotency_required)

    def test_manifests_do_not_create_live_connections(self):
        registry = build_default_registry()
        self.assertEqual(registry.configured_providers(), ())


if __name__ == "__main__":
    unittest.main()
