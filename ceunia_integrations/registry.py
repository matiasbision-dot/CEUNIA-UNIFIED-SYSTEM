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
            OperationCapability("foundry.models.invoke", ("microsoft.foundry.models.invoke",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("foundry.agents.run", ("microsoft.foundry.agents.run",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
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
    Provider.ANTHROPIC: ProviderManifest(
        provider=Provider.ANTHROPIC,
        display_name="Anthropic",
        api_family="Claude Messages API / tool use",
        operations=(
            OperationCapability("messages.create", ("anthropic.messages.create",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("models.list", ("anthropic.models.read",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
        ),
        environments=(Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://platform.claude.com/docs/en/api/overview",
    ),
    Provider.NVIDIA: ProviderManifest(
        provider=Provider.NVIDIA,
        display_name="NVIDIA",
        api_family="NVIDIA NIM inference microservices",
        operations=(
            # Inference transmits caller data and may incur cost; require explicit confirmation.
            OperationCapability("nim.inference", ("nvidia.nim.invoke",), True, allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("nim.health", ("nvidia.nim.health",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
        ),
        environments=(Environment.SANDBOX,),
        implementation_status="client_implemented_local_not_sandbox_connected",
        documentation_url="https://docs.api.nvidia.com/nim/docs/introduction",
    ),
    Provider.DEEPSEEK: ProviderManifest(
        provider=Provider.DEEPSEEK,
        display_name="DeepSeek",
        api_family="DeepSeek API / chat completions",
        operations=(
            OperationCapability("chat.completions.create", ("deepseek.chat.create",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("models.list", ("deepseek.models.read",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
        ),
        environments=(Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://api-docs.deepseek.com/",
    ),
    Provider.GOOGLE: ProviderManifest(
        provider=Provider.GOOGLE,
        display_name="Google",
        api_family="Gemini API / Vertex AI",
        operations=(
            OperationCapability("gemini.generate", ("google.gemini.generate",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("vertex.predict", ("google.vertex.predict",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
        ),
        environments=(Environment.SANDBOX, Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://ai.google.dev/gemini-api/docs",
    ),
    Provider.AWS: ProviderManifest(
        provider=Provider.AWS,
        display_name="Amazon Web Services",
        api_family="Amazon Bedrock Runtime",
        operations=(
            OperationCapability("bedrock.invoke", ("aws.bedrock.invoke",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
            OperationCapability("bedrock.converse", ("aws.bedrock.converse",), allowed_domains=(IntegrationDomain.CEUNIA_PLATFORM,)),
        ),
        environments=(Environment.SANDBOX, Environment.STAGING, Environment.PRODUCTION),
        documentation_url="https://docs.aws.amazon.com/bedrock/",
    ),
}

def build_default_registry() -> AdapterRegistry:
    """Return an empty runtime registry; no provider is connected by default."""
    return AdapterRegistry()
