"""Declared provider capabilities. These are plans, not live connections."""
from .contracts import (
    AdapterRegistry, Environment, OperationCapability, Provider, ProviderManifest,
)

PROVIDER_MANIFESTS = {
    Provider.GITHUB: ProviderManifest(
        provider=Provider.GITHUB,
        display_name="GitHub",
        api_family="GitHub REST/GraphQL, Apps, Actions, Webhooks",
        operations=(
            OperationCapability("repository.read", ("github.repository.read",)),
            OperationCapability("pull_request.read", ("github.pull_request.read",)),
            OperationCapability("actions.read", ("github.actions.read",)),
            OperationCapability("pull_request.create", ("github.pull_request.write",), True),
        ),
        environments=(Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://docs.github.com/en/rest",
    ),
    Provider.OPENAI: ProviderManifest(
        provider=Provider.OPENAI,
        display_name="OpenAI",
        api_family="Responses API / Agents SDK / MCP",
        operations=(
            OperationCapability("responses.create", ("openai.responses.create",)),
            OperationCapability("agents.run", ("openai.agents.run",)),
        ),
        environments=(Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://developers.openai.com/api/docs/guides/agents/sdk",
    ),
    Provider.MICROSOFT: ProviderManifest(
        provider=Provider.MICROSOFT,
        display_name="Microsoft",
        api_family="Microsoft Graph / Power BI / Azure",
        operations=(
            OperationCapability("graph.read", ("microsoft.graph.read",)),
            OperationCapability("powerbi.read", ("microsoft.powerbi.read",)),
            OperationCapability("graph.write", ("microsoft.graph.write",), True),
        ),
        environments=(Environment.SANDBOX, Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://learn.microsoft.com/graph/overview",
    ),
    Provider.MERCADO_PAGO: ProviderManifest(
        provider=Provider.MERCADO_PAGO,
        display_name="Mercado Pago",
        api_family="Checkout Pro / Orders API / Webhooks",
        operations=(
            OperationCapability("payment.read", ("mercadopago.payment.read",)),
            OperationCapability("checkout.create", ("mercadopago.checkout.create",), True, True),
            OperationCapability("refund.create", ("mercadopago.refund.create",), True, True),
            OperationCapability("webhook.receive", ("mercadopago.webhook.receive",)),
        ),
        environments=(Environment.SANDBOX, Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://www.mercadopago.com.ar/developers/es/docs",
    ),
}


def build_default_registry() -> AdapterRegistry:
    """Return an empty runtime registry; no provider is connected by default."""
    return AdapterRegistry()
