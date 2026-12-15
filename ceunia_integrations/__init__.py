"""CEUNIA ecosystem connector contracts. No provider network calls live here."""
from .contracts import (
    AdapterRegistry, AuthorizationGrant, Environment, EventEnvelope,
    ExecutionRequest, ExecutionResult, IntegrationDomain, OperationCapability,
    Provider, ProviderManifest, ResultStatus, validate_execution,
)
from .quality_gates import (
    IntegrationEvidence, IntegrationMetrics, QualityGateResult,
    evaluate_integration_quality,
)
from .registry import PROVIDER_MANIFESTS, build_default_registry

__all__ = [
    "AdapterRegistry", "AuthorizationGrant", "Environment", "EventEnvelope",
    "ExecutionRequest", "ExecutionResult", "IntegrationDomain",
    "OperationCapability", "Provider", "ProviderManifest", "ResultStatus",
    "validate_execution", "PROVIDER_MANIFESTS", "build_default_registry",
    "IntegrationEvidence", "IntegrationMetrics", "QualityGateResult",
    "evaluate_integration_quality",
]
