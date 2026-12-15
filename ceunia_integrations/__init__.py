"""CEUNIA ecosystem connector contracts. No provider network calls live here."""
from .contracts import (
    AdapterRegistry, AuthorizationGrant, Environment, EventEnvelope,
    ExecutionRequest, ExecutionResult, IntegrationDomain, OperationCapability,
    Provider, ProviderManifest, ResultStatus, validate_execution,
)
from .registry import PROVIDER_MANIFESTS, build_default_registry

__all__ = [
    "AdapterRegistry", "AuthorizationGrant", "Environment", "EventEnvelope",
    "ExecutionRequest", "ExecutionResult", "IntegrationDomain",
    "OperationCapability", "Provider", "ProviderManifest", "ResultStatus",
    "validate_execution", "PROVIDER_MANIFESTS", "build_default_registry",
]
