"""NVIDIA NIM implementation of CEUNIA's provider-neutral adapter contract.

Only sandbox operations are enabled. Every inference request passes the shared
identity/scope/tenant/domain gate and the fail-closed cost policy before network
I/O. Credentials are injected into the underlying client by the caller.
"""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from typing import Any, Mapping

from ceunia_integrations.contracts import (
    AuthorizationGrant, Environment, EventEnvelope, ExecutionRequest,
    ExecutionResult, IntegrationDomain, Provider, ProviderManifest,
    ResultStatus, validate_execution,
)
from ceunia_integrations.cost_controls import BudgetPolicy, validate_budgeted_execution
from ceunia_integrations.registry import PROVIDER_MANIFESTS
from .nvidia_nim import NvidiaNimClient, NvidiaNimError


def _canonical_hash(value: Any) -> str:
    try:
        encoded = json.dumps(
            value, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError):
        raise ValueError("event_payload_must_be_json_serializable") from None
    return sha256(encoded).hexdigest()


def _grant_fingerprint(grant: AuthorizationGrant) -> str:
    identity = {
        "provider": grant.provider.value,
        "tenant_id": grant.tenant_id,
        "scopes": sorted(grant.scopes),
        "environment": grant.environment.value,
        "expires_at": grant.expires_at.isoformat(),
        "domain": grant.domain.value,
        "product_id": grant.product_id,
        "purpose": grant.purpose,
        "credential_reference": grant.credential_reference,
    }
    return _canonical_hash(identity)


def _correlation_id(request: ExecutionRequest) -> str:
    return _canonical_hash({
        "provider": request.provider.value,
        "operation": request.operation,
        "tenant_id": request.tenant_id,
        "product_id": request.product_id,
        "payload": dict(request.payload),
    })


def _parse_timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("event_occurred_at_invalid") from None
    else:
        raise ValueError("event_occurred_at_required")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("event_occurred_at_must_be_timezone_aware")
    return parsed


def _sandbox_manifest() -> ProviderManifest:
    source = PROVIDER_MANIFESTS[Provider.NVIDIA]
    return ProviderManifest(
        provider=source.provider,
        display_name=source.display_name,
        api_family=source.api_family,
        operations=source.operations,
        environments=(Environment.SANDBOX,),
        implementation_status="implemented_local_sandbox_adapter_not_connected",
        documentation_url=source.documentation_url,
    )


class NvidiaNimProviderAdapter:
    """ProviderAdapter for NVIDIA NIM with CEUNIA authorization and budget gates.

    healthcheck() is local-only because the shared protocol's no-argument
    signature cannot carry an authorization grant. A remote health check is
    performed only through execute() with operation nim.health.
    revoke() blocks the exact grant locally; it does not revoke a provider token.
    """

    manifest = _sandbox_manifest()

    def __init__(
        self,
        client: NvidiaNimClient,
        *,
        budget_policy: BudgetPolicy | None = None,
    ) -> None:
        if client is None or not callable(getattr(client, "healthcheck", None)) or not callable(
            getattr(client, "chat_completions", None)
        ):
            raise TypeError("nvidia_nim_client_required")
        if budget_policy is not None and not isinstance(budget_policy, BudgetPolicy):
            raise TypeError("budget_policy_invalid")
        self._client = client
        self._budget_policy = budget_policy or BudgetPolicy()
        self._revoked_grants: set[str] = set()

    def healthcheck(self) -> bool:
        """Report local adapter configuration only; does not contact NVIDIA."""
        return self._client is not None

    def execute(
        self,
        request: ExecutionRequest,
        grant: AuthorizationGrant,
    ) -> ExecutionResult:
        if not isinstance(request, ExecutionRequest):
            raise PermissionError("invalid_execution_request")
        if not isinstance(grant, AuthorizationGrant):
            raise PermissionError("invalid_authorization_grant")
        validate_execution(request, self.manifest, grant)
        if _grant_fingerprint(grant) in self._revoked_grants:
            raise PermissionError("grant_revoked_locally")
        correlation_id = _correlation_id(request)

        if request.operation == "nim.health":
            try:
                passed = bool(self._client.healthcheck())
            except NvidiaNimError as exc:
                return ExecutionResult(
                    provider=Provider.NVIDIA,
                    operation=request.operation,
                    status=ResultStatus.UNKNOWN,
                    correlation_id=correlation_id,
                    reason=f"provider_healthcheck_failed:{str(exc)}",
                )
            return ExecutionResult(
                provider=Provider.NVIDIA,
                operation=request.operation,
                status=ResultStatus.SUCCEEDED if passed else ResultStatus.UNKNOWN,
                correlation_id=correlation_id,
                reason="provider_healthcheck_passed" if passed else "provider_not_ready",
            )

        if request.operation != "nim.inference":
            raise PermissionError("operation_not_supported_by_nvidia_nim_adapter")

        estimated_cost = request.payload.get("estimated_cost_usd")
        # Inference is potentially billable. Never let a caller label it free
        # by supplying zero or a non-finite/invalid estimate.
        try:
            positive_estimate = Decimal(str(estimated_cost))
        except (InvalidOperation, TypeError, ValueError):
            raise PermissionError("positive_cost_estimate_required") from None
        if not positive_estimate.is_finite() or positive_estimate <= 0:
            raise PermissionError("positive_cost_estimate_required")
        validate_budgeted_execution(
            request, self.manifest, grant, self._budget_policy, positive_estimate,
        )

        model = request.payload.get("model")
        messages = request.payload.get("messages")
        max_tokens = request.payload.get("max_tokens", 512)
        response = self._client.chat_completions(
            model=model, messages=messages, max_tokens=max_tokens,
        )
        if not isinstance(response, Mapping):
            raise ValueError("nvidia_nim_response_must_be_object")

        provider_reference = response.get("id")
        if not isinstance(provider_reference, str) or not provider_reference.strip():
            provider_reference = model if isinstance(model, str) else None

        return ExecutionResult(
            provider=Provider.NVIDIA,
            operation=request.operation,
            status=ResultStatus.SUCCEEDED,
            correlation_id=correlation_id,
            provider_reference=provider_reference,
            reason="inference_completed",
            output=dict(response),
        )

    def normalize_event(self, raw_event: Mapping[str, Any]) -> EventEnvelope:
        """Normalize caller-supplied response metadata; NIM webhooks are not claimed."""
        if not isinstance(raw_event, Mapping):
            raise ValueError("raw_event_must_be_mapping")
        payload = raw_event.get("payload")
        if not isinstance(payload, Mapping):
            raise ValueError("event_payload_must_be_mapping")

        domain = raw_event.get("domain", IntegrationDomain.CEUNIA_PLATFORM)
        if isinstance(domain, str):
            try:
                domain = IntegrationDomain(domain)
            except ValueError:
                raise ValueError("event_domain_invalid") from None
        if not isinstance(domain, IntegrationDomain):
            raise ValueError("event_domain_invalid")

        occurred_at = _parse_timestamp(raw_event.get("occurred_at"))
        received_at = datetime.now(timezone.utc)
        payload_hash = _canonical_hash(dict(payload))
        correlation_id = raw_event.get("correlation_id")
        source_reference = raw_event.get("source_reference")
        event_type = raw_event.get("event_type")
        required_strings = {
            "tenant_id": raw_event.get("tenant_id"),
            "product_id": raw_event.get("product_id"),
            "purpose": raw_event.get("purpose"),
            "resource_type": raw_event.get("resource_type"),
            "event_type": event_type,
            "correlation_id": correlation_id,
            "schema_version": raw_event.get("schema_version", "1.0"),
            "source_reference": source_reference,
        }
        for name, value in required_strings.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"event_{name}_required")

        event_id = raw_event.get("event_id")
        if not isinstance(event_id, str) or not event_id.strip():
            event_id = _canonical_hash({
                "provider": Provider.NVIDIA.value,
                "event_type": event_type,
                "correlation_id": correlation_id,
                "payload_hash": payload_hash,
                "occurred_at": occurred_at.isoformat(),
            })

        return EventEnvelope(
            event_id=event_id,
            provider=Provider.NVIDIA,
            tenant_id=required_strings["tenant_id"],
            domain=domain,
            product_id=required_strings["product_id"],
            purpose=required_strings["purpose"],
            resource_type=required_strings["resource_type"],
            event_type=event_type,
            occurred_at=occurred_at,
            received_at=received_at,
            correlation_id=correlation_id,
            schema_version=required_strings["schema_version"],
            source_reference=source_reference,
            payload_hash=payload_hash,
            sensitivity=raw_event.get("sensitivity", "internal"),
        )

    def revoke(self, grant: AuthorizationGrant) -> None:
        """Locally deny this exact grant; upstream credential revocation is separate."""
        if not isinstance(grant, AuthorizationGrant):
            raise ValueError("authorization_grant_required")
        if grant.provider is not Provider.NVIDIA:
            raise ValueError("nvidia_grant_required")
        self._revoked_grants.add(_grant_fingerprint(grant))
