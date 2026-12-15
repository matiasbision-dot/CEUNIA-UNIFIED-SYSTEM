"""Declared provider capabilities. These are plans, not live connections."""
from .contracts import (
    AdapterRegistry, Environment, IntegrationDomain, OperationCapability, Provider, ProviderManifest,
)

PROVIDER_MANIFESTS = {
    Provider.GITHUB: ProviderManifest(
        provider=Provider.GITHUB,
        display_name="GitHub",
        api_family="GitHub REST/GraphQL, Apps, Actions, Webhooks",
        operations=(
            OperationCapability("repository.read", ("github.repository.read",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("pull_request.read", ("github.pull_request.read",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("actions.read", ("github.actions.read",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("pull_request.create", ("github.pull_request.write",), True, allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
        ),
        environments=(Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://docs.github.com/en/rest",
    ),
    Provider.OPENAI: ProviderManifest(
        provider=Provider.OPENAI,
        display_name="OpenAI",
        api_family="Responses API / Agents SDK / MCP",
        operations=(
            OperationCapability("responses.create", ("openai.responses.create",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("agents.run", ("openai.agents.run",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
        ),
        environments=(Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://developers.openai.com/api/docs/guides/agents/sdk",
    ),
    Provider.MICROSOFT: ProviderManifest(
        provider=Provider.MICROSOFT,
        display_name="Microsoft",
        api_family="Microsoft Graph / Power BI / Azure",
        operations=(
            OperationCapability("graph.read", ("microsoft.graph.read",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("powerbi.read", ("microsoft.powerbi.read",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("graph.write", ("microsoft.graph.write",), True, allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
        ),
        environments=(Environment.SANDBOX, Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://learn.microsoft.com/graph/overview",
    ),
    Provider.MERCADO_PAGO: ProviderManifest(
        provider=Provider.MERCADO_PAGO,
        display_name="Mercado Pago",
        api_family="Checkout Pro / Orders API / Webhooks",
        operations=(
            OperationCapability("payment.read", ("mercadopago.payment.read",), allowed_domains=(IntegrationDomain.ONECLICK,)),
            OperationCapability("checkout.create", ("mercadopago.checkout.create",), True, True, (IntegrationDomain.ONECLICK,)),
            OperationCapability("refund.create", ("mercadopago.refund.create",), True, True, (IntegrationDomain.ONECLICK,)),
            OperationCapability("webhook.receive", ("mercadopago.webhook.receive",), allowed_domains=(IntegrationDomain.ONECLICK,)),
        ),
        environments=(Environment.SANDBOX, Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://www.mercadopago.com.ar/developers/es/docs",
    ),
}


def build_default_registry() -> AdapterRegistry:
    """Return an empty runtime registry; no provider is connected by default."""
    return AdapterRegistry()
