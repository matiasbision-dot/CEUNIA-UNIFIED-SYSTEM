"""CEUNIA Ω integration readiness kernel.

Provider-neutral preparation only: this module inventories integrations, checks
configuration presence without exposing secret values, enforces domain/scope
boundaries, and creates privacy-minimised event envelopes. It performs no
network calls and never executes provider actions.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
import os
import re
from typing import Iterable, Mapping


class IntegrationDomain(str, Enum):
    CEUNIA_PLATFORM = "CEUNIA_PLATFORM"
    ONECLICK = "ONECLICK"
    ECOSYSTEM_PARTNERS = "ECOSYSTEM_PARTNERS"


class ReadinessStatus(str, Enum):
    NOT_CONFIGURED = "not_configured"
    CREDENTIALS_PRESENT = "credentials_present_authorization_pending"
    AUTHORIZED_UNVERIFIED = "authorized_not_verified"
    HEALTHCHECK_PASSED = "healthcheck_passed"


@dataclass(frozen=True)
class IntegrationSpec:
    provider: str
    domains: tuple[IntegrationDomain, ...]
    capabilities: tuple[str, ...]
    required_env: tuple[str, ...] = ()
    optional_env: tuple[str, ...] = ()
    sandbox_supported: bool = False
    external_effects: tuple[str, ...] = ()
    notes: str = ""

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[a-z][a-z0-9_]{1,47}", self.provider):
            raise ValueError("invalid_provider_id")
        if not self.domains or any(not isinstance(x, IntegrationDomain) for x in self.domains):
            raise ValueError("at_least_one_valid_domain_required")
        if not self.capabilities or any(not x.strip() for x in self.capabilities):
            raise ValueError("capabilities_required")
        for name in self.required_env + self.optional_env:
            if not re.fullmatch(r"[A-Z][A-Z0-9_]{1,79}", name):
                raise ValueError("invalid_environment_variable_name")
        if set(self.required_env) & set(self.optional_env):
            raise ValueError("environment_variable_cannot_be_required_and_optional")


@dataclass(frozen=True)
class HealthcheckEvidence:
    """Structured adapter evidence; structure is validated, authenticity is not.

    evidence_ref should point to an independently retained adapter log or receipt.
    This record is not a cryptographic signature and must not be treated as proof
    of provider identity unless the adapter verifies that separately.
    """
    provider: str
    domain: IntegrationDomain
    verifier: str
    evidence_ref: str
    checked_at: datetime
    expires_at: datetime
    passed: bool = True

    def validate(self, *, provider: str, domain: IntegrationDomain,
                  now: datetime | None = None) -> None:
        if self.provider != provider or self.domain is not domain:
            raise ValueError("healthcheck_evidence_subject_mismatch")
        if not self.verifier.strip() or not self.evidence_ref.strip():
            raise ValueError("healthcheck_evidence_reference_required")
        if not self.passed:
            raise ValueError("healthcheck_evidence_not_passed")
        if (self.checked_at.tzinfo is None or self.checked_at.utcoffset() is None
                or self.expires_at.tzinfo is None or self.expires_at.utcoffset() is None):
            raise ValueError("timezone_aware_healthcheck_timestamps_required")
        current = now or datetime.now(timezone.utc)
        if self.checked_at > current:
            raise ValueError("healthcheck_evidence_from_future")
        if self.expires_at <= current or self.expires_at <= self.checked_at:
            raise ValueError("healthcheck_evidence_expired_or_invalid")


@dataclass(frozen=True)
class IntegrationReadiness:
    provider: str
    domain: str
    status: str
    missing_required_env: tuple[str, ...]
    present_optional_env: tuple[str, ...]
    required_capabilities: tuple[str, ...]
    authorized_scopes: tuple[str, ...]
    checked_at: str
    secret_values_exposed: bool = False
    network_check_performed: bool = False


class IntegrationRegistry:
    """Explicit allowlist. No provider is enabled merely by being listed."""

    def __init__(self, specs: Iterable[IntegrationSpec] | None = None) -> None:
        self._specs: dict[str, IntegrationSpec] = {}
        for spec in specs or default_catalogue():
            self.register(spec)

    def register(self, spec: IntegrationSpec) -> None:
        if not isinstance(spec, IntegrationSpec):
            raise TypeError("integration_spec_required")
        if spec.provider in self._specs:
            raise ValueError("duplicate_provider")
        self._specs[spec.provider] = spec

    def providers(self) -> tuple[str, ...]:
        return tuple(sorted(self._specs))

    def get(self, provider: str) -> IntegrationSpec:
        try:
            return self._specs[provider]
        except KeyError as exc:
            raise ValueError("provider_not_allowlisted") from exc

    def assess(
        self,
        provider: str,
        domain: IntegrationDomain,
        *,
        environ: Mapping[str, str] | None = None,
        authorized_scopes: Iterable[str] = (),
        required_capabilities: Iterable[str] = (),
        healthcheck_passed: bool = False,
        healthcheck_evidence: HealthcheckEvidence | None = None,
    ) -> IntegrationReadiness:
        spec = self.get(provider)
        if domain not in spec.domains:
            raise PermissionError("provider_not_permitted_for_domain")
        env = os.environ if environ is None else environ
        missing = tuple(sorted(name for name in spec.required_env if not env.get(name)))
        optional = tuple(sorted(name for name in spec.optional_env if env.get(name)))
        scopes = tuple(sorted(set(authorized_scopes)))
        caps = tuple(sorted(set(required_capabilities)))
        unknown_caps = set(caps) - set(spec.capabilities)
        if unknown_caps:
            raise ValueError("requested_capability_not_declared")
        if healthcheck_passed and healthcheck_evidence is None:
            raise ValueError("healthcheck_evidence_required")
        if healthcheck_evidence is not None:
            healthcheck_evidence.validate(provider=provider, domain=domain)
        if missing:
            status = ReadinessStatus.NOT_CONFIGURED
        elif healthcheck_evidence is not None and scopes:
            status = ReadinessStatus.HEALTHCHECK_PASSED
        elif scopes:
            status = ReadinessStatus.AUTHORIZED_UNVERIFIED
        else:
            status = ReadinessStatus.CREDENTIALS_PRESENT
        return IntegrationReadiness(
            provider=provider,
            domain=domain.value,
            status=status.value,
            missing_required_env=missing,
            present_optional_env=optional,
            required_capabilities=caps,
            authorized_scopes=scopes,
            checked_at=datetime.now(timezone.utc).isoformat(),
        )


@dataclass(frozen=True)
class EventEnvelope:
    event_id: str
    provider: str
    domain: str
    event_type: str
    occurred_at: str
    received_at: str
    correlation_id: str
    schema_version: str
    payload_hash: str
    sensitivity: str = "metadata_only"


def stable_hash(value: object) -> str:
    """SHA-256 over canonical JSON; callers should pass minimised metadata."""
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def make_event_envelope(
    *,
    provider: str,
    domain: IntegrationDomain,
    event_type: str,
    payload_metadata: Mapping[str, object],
    correlation_id: str,
    occurred_at: datetime | None = None,
    schema_version: str = "1.0",
) -> EventEnvelope:
    """Create a metadata-only envelope; raw payload is deliberately not retained."""
    if not re.fullmatch(r"[a-z][a-z0-9_]{1,47}", provider):
        raise ValueError("invalid_provider_id")
    if not isinstance(domain, IntegrationDomain):
        raise ValueError("invalid_domain")
    if not event_type.strip() or not correlation_id.strip():
        raise ValueError("event_type_and_correlation_id_required")
    timestamp = occurred_at or datetime.now(timezone.utc)
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("timezone_aware_timestamp_required")
    payload_hash = stable_hash(payload_metadata)
    event_id = stable_hash({
        "provider": provider,
        "domain": domain.value,
        "event_type": event_type,
        "correlation_id": correlation_id,
        "payload_hash": payload_hash,
        "occurred_at": timestamp.isoformat(),
    })
    return EventEnvelope(
        event_id=event_id,
        provider=provider,
        domain=domain.value,
        event_type=event_type,
        occurred_at=timestamp.isoformat(),
        received_at=datetime.now(timezone.utc).isoformat(),
        correlation_id=correlation_id,
        schema_version=schema_version,
        payload_hash=payload_hash,
    )


def default_catalogue() -> tuple[IntegrationSpec, ...]:
    """Preparation catalogue, not a claim that any provider is connected."""
    P, O, E = IntegrationDomain.CEUNIA_PLATFORM, IntegrationDomain.ONECLICK, IntegrationDomain.ECOSYSTEM_PARTNERS
    return (
        IntegrationSpec("github", (P, O), ("repositories_read", "issues_read", "pull_requests_read", "actions_read", "webhooks"), ("GITHUB_APP_ID",), ("GITHUB_PRIVATE_KEY", "GITHUB_WEBHOOK_SECRET"), True, ("repository_write", "workflow_dispatch")),
        IntegrationSpec("openai", (P, O), ("responses", "embeddings", "agents", "mcp_tools"), ("OPENAI_API_KEY",), ("OPENAI_PROJECT_ID",), True, ("model_requests", "tool_calls")),
        IntegrationSpec("microsoft_graph", (P, O), ("profile_read", "mail_read", "calendar_read", "teams_read", "sharepoint_read"), ("MICROSOFT_CLIENT_ID", "MICROSOFT_TENANT_ID"), ("MICROSOFT_CLIENT_SECRET",), True, ("mail_send", "calendar_write", "file_write")),
        IntegrationSpec("mercado_pago", (O,), ("checkout_create", "payment_status_read", "webhook_receive"), ("MERCADOPAGO_ACCESS_TOKEN",), ("MERCADOPAGO_WEBHOOK_SECRET",), True, ("payment_create", "refund")),
        IntegrationSpec("posthog", (P, E), ("events_capture", "events_query", "feature_flags_read"), ("POSTHOG_PROJECT_API_KEY", "POSTHOG_HOST"), ("POSTHOG_PERSONAL_API_KEY",), True, ("analytics_event_capture",)),
        IntegrationSpec("langgraph", (P,), ("stateful_workflows", "checkpoints", "human_interrupts"), (), (), True),
        IntegrationSpec("crewai", (P,), ("multi_agent_teams", "task_delegation"), (), (), True),
        IntegrationSpec("google_cloud", (P, E), ("compute", "storage", "identity", "observability"), ("GOOGLE_CLOUD_PROJECT",), ("GOOGLE_APPLICATION_CREDENTIALS",), True, ("cloud_resource_creation",)),
        IntegrationSpec("aws", (P, E), ("compute", "storage", "identity", "observability"), ("AWS_REGION",), ("AWS_ROLE_ARN",), True, ("cloud_resource_creation",)),
        IntegrationSpec("nvidia", (P, E), ("accelerated_inference", "simulation", "graphics"), (), (), True),
        IntegrationSpec("meta_xr", (P, E), ("xr_identity", "spatial_experiences", "device_runtime"), (), (), True),
        IntegrationSpec("salesforce", (E,), ("crm_read", "crm_write", "workflow_events"), ("SALESFORCE_CLIENT_ID",), ("SALESFORCE_CLIENT_SECRET",), True, ("crm_write",)),
        IntegrationSpec("slack", (P, E), ("messages_read", "notifications", "events"), ("SLACK_BOT_TOKEN",), ("SLACK_SIGNING_SECRET",), True, ("message_send",)),
        IntegrationSpec("stripe", (E,), ("checkout", "payment_status", "billing"), ("STRIPE_SECRET_KEY",), ("STRIPE_WEBHOOK_SECRET",), True, ("payment_create", "refund")),
    )
