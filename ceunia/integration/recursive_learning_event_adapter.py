"""Consent-gated ingestion bridge from normalized CEUNIA events to recursive learning.

The adapter accepts already-normalized provider events. It does not connect to
providers, poll APIs, or schedule work. The host supplies events and a trusted
authorization callback. Raw event payloads are validated and hashed but never
persisted by this adapter.
"""
from __future__ import annotations

from datetime import timezone
import hashlib
import json
import math
from threading import RLock
from typing import Any, Callable, Mapping

from ceunia_integrations.contracts import (
    EventEnvelope, IntegrationDomain, Provider,
)
from ceunia.recursive_meta_learning import RecursivePredictiveMetaLearner
from ceunia.neogenesis_consent import ConsentRegistry

INGEST_SCOPE_PREFIX = "recursive_meta_learning"


class ConsentRegistryAuthorizer:
    """Bind ingestion authorization to the same Ω12 ledger as the learner."""

    def __init__(self, registry: ConsentRegistry, *, subject_ref_resolver: Callable[[EventEnvelope], str]):
        if not isinstance(registry, ConsentRegistry):
            raise TypeError("neogenesis_consent_registry_required")
        if not callable(subject_ref_resolver):
            raise ValueError("subject_ref_resolver_required")
        self.registry = registry
        self.ledger = registry.ledger
        self.subject_ref_resolver = subject_ref_resolver

    def __call__(self, envelope: EventEnvelope, scope: str, at: str) -> dict:
        subject_ref = self.subject_ref_resolver(envelope)
        return self.registry.authorize(subject_ref, scope, at=at)


def _canonical(value: Mapping[str, Any]) -> str:
    return json.dumps(
        dict(value), sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    )


def _utc(value) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("event_timestamp_must_be_timezone_aware")
    return value.astimezone(timezone.utc).isoformat(
        timespec="microseconds"
    ).replace("+00:00", "Z")


class RecursiveLearningEventAdapter:
    """Route allowlisted, consent-authorized scalar event metrics into Ω RML."""

    def __init__(
        self,
        *,
        learner: RecursivePredictiveMetaLearner,
        authorize: Callable[[EventEnvelope, str, str], Any],
        metric_fields: Mapping[str, str],
        allowed_providers: set[Provider] | frozenset[Provider],
        allowed_domains: set[IntegrationDomain] | frozenset[IntegrationDomain],
        max_payload_bytes: int = 16_384,
    ) -> None:
        if not isinstance(learner, RecursivePredictiveMetaLearner):
            raise TypeError("recursive_predictive_meta_learner_required")
        if learner.ledger is None:
            raise ValueError("durable_omega12_ledger_required")
        if not callable(authorize):
            raise ValueError("trusted_authorization_callback_required")
        if getattr(authorize, "ledger", learner.ledger) is not learner.ledger:
            raise ValueError("consent_registry_must_share_learner_omega12_ledger")
        if not isinstance(metric_fields, Mapping) or not metric_fields:
            raise ValueError("explicit_event_metric_field_allowlist_required")
        normalized = {}
        for event_type, field_name in metric_fields.items():
            if (not isinstance(event_type, str) or not event_type.strip()
                    or not isinstance(field_name, str) or not field_name.strip()):
                raise ValueError("invalid_metric_field_allowlist")
            normalized[event_type] = field_name
        if not allowed_providers or any(not isinstance(p, Provider) for p in allowed_providers):
            raise ValueError("explicit_provider_allowlist_required")
        if not allowed_domains or any(not isinstance(d, IntegrationDomain) for d in allowed_domains):
            raise ValueError("explicit_domain_allowlist_required")
        if isinstance(max_payload_bytes, bool) or not isinstance(max_payload_bytes, int) or max_payload_bytes < 128:
            raise ValueError("max_payload_bytes_must_be_at_least_128")
        self.learner = learner
        self.authorize = authorize
        self.metric_fields = normalized
        self.allowed_providers = frozenset(allowed_providers)
        self.allowed_domains = frozenset(allowed_domains)
        self.max_payload_bytes = max_payload_bytes
        self._ingest_lock = RLock()

    def ingest(self, envelope: EventEnvelope, payload: Mapping[str, Any]) -> dict:
        # Serialize updates within this adapter instance. Deploy one active
        # writer per learner/ledger until cross-process stream locking exists.
        with self._ingest_lock:
            return self._ingest_locked(envelope, payload)

    def _ingest_locked(self, envelope: EventEnvelope, payload: Mapping[str, Any]) -> dict:
        if not isinstance(envelope, EventEnvelope):
            raise ValueError("normalized_event_envelope_required")
        if not isinstance(payload, Mapping):
            raise ValueError("event_payload_must_be_mapping")
        if envelope.provider not in self.allowed_providers:
            raise PermissionError("event_provider_not_allowlisted")
        if envelope.domain not in self.allowed_domains:
            raise PermissionError("event_domain_not_allowlisted")
        if envelope.sensitivity not in {"public", "internal"}:
            raise PermissionError("event_sensitivity_not_allowed")
        metric_field = self.metric_fields.get(envelope.event_type)
        if metric_field is None:
            raise PermissionError("event_type_not_allowlisted")
        try:
            serialized = _canonical(payload)
        except (TypeError, ValueError) as exc:
            raise ValueError("event_payload_not_canonical_json") from exc
        encoded = serialized.encode("utf-8")
        if len(encoded) > self.max_payload_bytes:
            raise ValueError("event_payload_exceeds_size_limit")
        digest = hashlib.sha256(encoded).hexdigest()
        if digest != envelope.payload_hash:
            raise ValueError("event_payload_hash_mismatch")
        if metric_field not in payload:
            raise ValueError("allowlisted_metric_missing")
        value = payload[metric_field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("allowlisted_metric_must_be_finite_number")
        try:
            numeric_value = float(value)
        except (OverflowError, ValueError) as exc:
            raise ValueError("allowlisted_metric_must_be_finite_number") from exc
        if not math.isfinite(numeric_value):
            raise ValueError("allowlisted_metric_must_be_finite_number")

        occurred_at = _utc(envelope.occurred_at)
        scope = f"{INGEST_SCOPE_PREFIX}:{envelope.provider.value}:{envelope.product_id}:{envelope.event_type}"
        authorization = self.authorize(envelope, scope, occurred_at)
        allowed = authorization is True or (
            isinstance(authorization, Mapping) and authorization.get("authorized") is True
        )
        if not allowed:
            raise PermissionError("recursive_learning_consent_or_authorization_denied")

        # Stream identity is derived from the normalized source dimensions and
        # is hashed again by the learner before persistence. SHA-256 alone is
        # pseudonymization, not guaranteed anonymity for guessable identifiers.
        stream_id = "|".join((
            envelope.provider.value, envelope.tenant_id, envelope.product_id,
            envelope.resource_type, envelope.event_type, metric_field,
        ))
        event_identity = "|".join((envelope.provider.value, envelope.tenant_id,
                                   envelope.product_id, envelope.event_id))
        event_identity_digest = hashlib.sha256(event_identity.encode("utf-8")).hexdigest()
        source_event_digest = hashlib.sha256(
            "|".join((event_identity, digest, occurred_at)).encode("utf-8")
        ).hexdigest()
        deterministic_event_id = "recursive-meta-ingest:" + event_identity_digest
        result = self.learner.observe(
            stream_id, numeric_value, timestamp=occurred_at,
            event_id=deterministic_event_id,
            source_event_digest=source_event_digest,
        )
        return {
            "status": "duplicate" if result.get("duplicate") else "ingested",
            "event_ref": source_event_digest,
            "provider": envelope.provider.value,
            "event_type": envelope.event_type,
            "metric": metric_field,
            "observation": result,
            "authorization_scope": scope,
            "raw_payload_persisted": False,
        }
