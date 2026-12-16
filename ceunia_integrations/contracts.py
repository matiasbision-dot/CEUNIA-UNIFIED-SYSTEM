"""Provider-neutral contracts for CEUNIA ecosystem integrations.

This module defines policy and data shapes, not live API clients or credentials.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Mapping, Protocol


class Provider(str, Enum):
    GITHUB = "github"
    OPENAI = "openai"
    MICROSOFT = "microsoft"
    MERCADO_PAGO = "mercado_pago"
    NVIDIA = "nvidia"
    ANTHROPIC = "anthropic"
    DEEPSEEK = "deepseek"
    GOOGLE = "google"
    AWS = "aws"


class IntegrationDomain(str, Enum):
    CEUNIA_PLATFORM = "ceunia_platform"
    ONECLICK = "oneclick"
    ECOSYSTEM_PARTNERS = "ecosystem_partners"


class Environment(str, Enum):
    SANDBOX = "sandbox"
    STAGING = "staging"
    PRODUCTION = "production"


class ResultStatus(str, Enum):
    NOT_CONFIGURED = "not_configured"
    ACCEPTED = "accepted"
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    REJECTED = "rejected"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class OperationCapability:
    operation: str
    required_scopes: tuple[str, ...] = ()
    external_effects: bool = False
    idempotency_required: bool = False
    allowed_domains: tuple[IntegrationDomain, ...] = ()


@dataclass(frozen=True)
class ProviderManifest:
    provider: Provider
    display_name: str
    api_family: str
    operations: tuple[OperationCapability, ...]
    environments: tuple[Environment, ...] = (Environment.SANDBOX, Environment.STAGING)
    implementation_status: str = "specification_only"
    documentation_url: str = ""

    def operation(self, name: str) -> OperationCapability | None:
        return next((item for item in self.operations if item.operation == name), None)


@dataclass(frozen=True)
class AuthorizationGrant:
    provider: Provider
    tenant_id: str
    scopes: frozenset[str]
    environment: Environment
    expires_at: datetime
    domain: IntegrationDomain
    product_id: str
    purpose: str
    # Store a secret-manager reference here, never an access token.
    credential_reference: str = ""


@dataclass(frozen=True)
class ExecutionRequest:
    provider: Provider
    operation: str
    tenant_id: str
    environment: Environment
    domain: IntegrationDomain
    product_id: str
    purpose: str
    payload: Mapping[str, Any] = field(default_factory=dict)
    idempotency_key: str | None = None
    user_confirmed: bool = False


@dataclass(frozen=True)
class ExecutionResult:
    provider: Provider
    operation: str
    status: ResultStatus
    correlation_id: str
    provider_reference: str | None = None
    reason: str = ""
    # Returned to the caller only; adapters must not persist provider output by default.
    output: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class EventEnvelope:
    event_id: str
    provider: Provider
    tenant_id: str
    domain: IntegrationDomain
    product_id: str
    purpose: str
    resource_type: str
    event_type: str
    occurred_at: datetime
    received_at: datetime
    correlation_id: str
    schema_version: str
    source_reference: str
    payload_hash: str
    sensitivity: str = "internal"

    def __post_init__(self) -> None:
        if not isinstance(self.provider, Provider):
            raise ValueError("invalid event provider")
        if not isinstance(self.domain, IntegrationDomain):
            raise ValueError("invalid integration domain")
        required = (
            self.event_id, self.tenant_id, self.product_id, self.purpose,
            self.resource_type, self.event_type, self.correlation_id,
            self.schema_version, self.source_reference, self.payload_hash,
        )
        if any(not isinstance(value, str) or not value.strip() for value in required):
            raise ValueError("event envelope fields cannot be empty")
        for timestamp in (self.occurred_at, self.received_at):
            if (
                not isinstance(timestamp, datetime)
                or timestamp.tzinfo is None
                or timestamp.utcoffset() is None
            ):
                raise ValueError("event timestamps must be timezone-aware")
        if self.sensitivity not in {"public", "internal", "confidential", "restricted"}:
            raise ValueError("unsupported sensitivity label")


class ProviderAdapter(Protocol):
    manifest: ProviderManifest

    def healthcheck(self) -> bool: ...
    def execute(self, request: ExecutionRequest, grant: AuthorizationGrant) -> ExecutionResult: ...
    def normalize_event(self, raw_event: Mapping[str, Any]) -> EventEnvelope: ...
    def revoke(self, grant: AuthorizationGrant) -> None: ...


class AdapterRegistry:
    """Registry for explicitly configured adapters; manifests are not adapters."""
    def __init__(self) -> None:
        self._adapters: dict[Provider, ProviderAdapter] = {}

    def register(self, adapter: ProviderAdapter) -> None:
        if not isinstance(adapter.manifest, ProviderManifest):
            raise ValueError("invalid provider manifest")
        provider = adapter.manifest.provider
        if not isinstance(provider, Provider):
            raise ValueError("invalid adapter provider")
        if provider in self._adapters:
            raise ValueError(f"adapter already registered: {provider.value}")
        self._adapters[provider] = adapter

    def get(self, provider: Provider) -> ProviderAdapter | None:
        if not isinstance(provider, Provider):
            return None
        return self._adapters.get(provider)

    def configured_providers(self) -> tuple[Provider, ...]:
        return tuple(sorted(self._adapters, key=lambda item: item.value))


def validate_execution(
    request: ExecutionRequest,
    manifest: ProviderManifest,
    grant: AuthorizationGrant,
    *,
    now: datetime | None = None,
) -> None:
    """Fail closed before any provider adapter is allowed to execute."""
    if not isinstance(request, ExecutionRequest):
        raise PermissionError("invalid_execution_request")
    if not isinstance(manifest, ProviderManifest):
        raise PermissionError("invalid_provider_manifest")
    if not isinstance(grant, AuthorizationGrant):
        raise PermissionError("invalid_authorization_grant")
    now = now or datetime.now(timezone.utc)
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise PermissionError("invalid_validation_timestamp")
    if not isinstance(manifest.provider, Provider):
        raise PermissionError("invalid_manifest_provider")
    if not isinstance(request.provider, Provider) or not isinstance(grant.provider, Provider):
        raise PermissionError("invalid_provider_type")
    if not isinstance(request.environment, Environment) or not isinstance(grant.environment, Environment):
        raise PermissionError("invalid_environment_type")
    if not isinstance(manifest.environments, tuple) or any(
        not isinstance(item, Environment) for item in manifest.environments
    ):
        raise PermissionError("invalid_manifest_environments")
    if not isinstance(request.operation, str) or not request.operation.strip():
        raise PermissionError("invalid_operation")
    capability = manifest.operation(request.operation)
    if capability is None:
        raise PermissionError("operation_not_declared")
    if not isinstance(capability, OperationCapability):
        raise PermissionError("invalid_operation_capability")
    if not isinstance(request.domain, IntegrationDomain):
        raise PermissionError("invalid_integration_domain")
    if not isinstance(grant.domain, IntegrationDomain):
        raise PermissionError("invalid_grant_domain")
    if not isinstance(capability.allowed_domains, tuple) or any(
        not isinstance(item, IntegrationDomain) for item in capability.allowed_domains
    ):
        raise PermissionError("invalid_capability_domains")
    if not isinstance(capability.required_scopes, tuple) or any(
        not isinstance(scope, str) or not scope.strip()
        for scope in capability.required_scopes
    ):
        raise PermissionError("invalid_required_scopes")
    if not isinstance(grant.scopes, (set, frozenset)) or any(
        not isinstance(scope, str) or not scope.strip() for scope in grant.scopes
    ):
        raise PermissionError("invalid_grant_scopes")
    if not isinstance(request.user_confirmed, bool):
        raise PermissionError("invalid_confirmation_type")
    if request.provider != manifest.provider or grant.provider != request.provider:
        raise PermissionError("provider_mismatch")
    if request.tenant_id != grant.tenant_id:
        raise PermissionError("tenant_mismatch")
    if request.environment != grant.environment:
        raise PermissionError("environment_mismatch")
    if request.domain != grant.domain:
        raise PermissionError("domain_mismatch")
    if request.domain not in capability.allowed_domains:
        raise PermissionError("operation_not_allowed_for_domain")
    if request.product_id != grant.product_id:
        raise PermissionError("product_mismatch")
    if request.purpose != grant.purpose:
        raise PermissionError("purpose_mismatch")
    for name, value in (
        ("tenant_id", request.tenant_id),
        ("product_id", request.product_id),
        ("purpose", request.purpose),
    ):
        if not isinstance(value, str) or not value.strip():
            raise PermissionError(f"{name}_required")
    if request.environment not in manifest.environments:
        raise PermissionError("environment_not_supported")
    if (
        not isinstance(grant.expires_at, datetime)
        or grant.expires_at.tzinfo is None
        or grant.expires_at.utcoffset() is None
    ):
        raise PermissionError("invalid_grant_expiration")
    if grant.expires_at <= now:
        raise PermissionError("grant_expired")
    if not set(capability.required_scopes).issubset(grant.scopes):
        raise PermissionError("insufficient_scope")
    if capability.external_effects and not request.user_confirmed:
        raise PermissionError("explicit_confirmation_required")
    if capability.idempotency_required and (
        not isinstance(request.idempotency_key, str) or not request.idempotency_key.strip()
    ):
        raise PermissionError("idempotency_key_required")
