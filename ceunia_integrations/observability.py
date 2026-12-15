"""Privacy-first, optional PostHog telemetry for CEUNIA.

No prompts, free text, personal identifiers, payment details, credentials, or
learning-cluster content are accepted. Analytics is best-effort and never
controls business operations.
"""
from __future__ import annotations

import os
import re
import uuid
import warnings
from typing import Any, Callable, Mapping

ALLOWED_EVENTS = {
    "ceunia_module_invoked",
    "ceunia_operation_completed",
    "ceunia_pa_evaluated",
    "ceunia_integration_health",
    "ceunia_error_classified",
    "oneclick_request_stage_changed",
    "oneclick_checkout_state_changed",
}
ALLOWED_ENVIRONMENTS = {"local", "test", "staging", "production"}
ALLOWED_OUTCOMES = {"success", "failure", "timeout", "denied", "skipped"}
ALLOWED_DECISIONS = {"act", "wait", "ask", "abstain"}
ALLOWED_SOURCES = {"backend", "web", "mobile", "worker", "test"}
ALLOWED_STAGES = {"requested", "reviewed", "accepted", "assigned", "completed", "cancelled"}
ALLOWED_CHECKOUT_STATES = {"created", "pending", "approved", "rejected", "cancelled", "refunded"}

PROPERTY_RULES = {
    "schema_version": str,
    "environment": str,
    "module": str,
    "correlation_id": str,
    "duration_ms": int,
    "outcome": str,
    "reason_code": str,
    "release": str,
    "source": str,
    "provider": str,
    "available": bool,
    "decision": str,
    "stage": str,
    "checkout_state": str,
    "error_class": str,
    "operation_code": str,
}
EVENT_PROPERTIES = {
    "ceunia_module_invoked": {"module", "environment", "correlation_id", "source", "release"},
    "ceunia_operation_completed": {"module", "environment", "correlation_id", "duration_ms", "outcome", "reason_code", "source", "release", "operation_code"},
    "ceunia_pa_evaluated": {"module", "environment", "correlation_id", "decision", "reason_code", "source", "release"},
    "ceunia_integration_health": {"module", "environment", "correlation_id", "provider", "available", "duration_ms", "source", "release"},
    "ceunia_error_classified": {"module", "environment", "correlation_id", "error_class", "release", "source"},
    "oneclick_request_stage_changed": {"environment", "correlation_id", "stage", "source", "release"},
    "oneclick_checkout_state_changed": {"environment", "correlation_id", "checkout_state", "source", "release"},
}
ENUM_RULES = {
    "environment": ALLOWED_ENVIRONMENTS,
    "outcome": ALLOWED_OUTCOMES,
    "decision": ALLOWED_DECISIONS,
    "source": ALLOWED_SOURCES,
    "stage": ALLOWED_STAGES,
    "checkout_state": ALLOWED_CHECKOUT_STATES,
}
MAX_PROPERTY_LENGTH = 96
SAFE_TOKEN = re.compile(r"^[A-Za-z][A-Za-z0-9_.:/-]{0,95}$")


def validate_event(event: str, properties: Mapping[str, Any]) -> dict[str, Any]:
    """Return a normalized safe payload or reject it before network transmission."""
    if event not in ALLOWED_EVENTS:
        raise ValueError("event_not_allowlisted")
    if not isinstance(properties, Mapping):
        raise ValueError("properties_must_be_mapping")
    allowed = EVENT_PROPERTIES[event]
    if set(properties) - allowed:
        raise ValueError("property_not_allowlisted")
    clean: dict[str, Any] = {"schema_version": "1.0"}
    for key, value in properties.items():
        expected = PROPERTY_RULES.get(key)
        if expected is None or type(value) is not expected:
            raise ValueError("invalid_property_type")
        if isinstance(value, str):
            if not value or len(value) > MAX_PROPERTY_LENGTH or value.strip() != value:
                raise ValueError("invalid_property_value")
            if key in ENUM_RULES and value not in ENUM_RULES[key]:
                raise ValueError("invalid_enum_value")
            if key not in ENUM_RULES and key != "correlation_id":
                if not SAFE_TOKEN.fullmatch(value) or sum(char.isdigit() for char in value) >= 7:
                    raise ValueError("unsafe_string_value")
        if key == "duration_ms" and value < 0:
            raise ValueError("invalid_duration")
        clean[key] = value
    if "correlation_id" in clean:
        try:
            uuid.UUID(clean["correlation_id"])
        except (ValueError, AttributeError):
            raise ValueError("correlation_id_must_be_uuid") from None
    return clean


class NoopTelemetrySink:
    """Safe default: telemetry is disabled and business work continues."""
    enabled = False

    def capture(self, event: str, properties: Mapping[str, Any]) -> bool:
        return False

    def flush(self) -> None:
        return None


class PostHogTelemetrySink:
    """Optional PostHog sink. Uses an anonymous per-process ID, never user identity."""
    enabled = True

    def __init__(self, client: Any) -> None:
        self._client = client
        self._distinct_id = uuid.uuid4().hex

    @classmethod
    def from_env(
        cls,
        client_factory: Callable[..., Any] | None = None,
        environ: Mapping[str, str] | None = None,
    ) -> NoopTelemetrySink | "PostHogTelemetrySink":
        env = os.environ if environ is None else environ
        enabled = env.get("CEUNIA_TELEMETRY_ENABLED", "").lower() == "true"
        if not enabled:
            return NoopTelemetrySink()
        api_key = env.get("POSTHOG_PROJECT_API_KEY", "")
        host = env.get("POSTHOG_HOST", "")
        if not api_key or not host:
            message = "POSTHOG_PROJECT_API_KEY and POSTHOG_HOST are required; telemetry is disabled."
            if env.get("CEUNIA_ENVIRONMENT", "local") != "production":
                warnings.warn(message, RuntimeWarning, stacklevel=2)
            return NoopTelemetrySink()
        if client_factory is None:
            try:
                from posthog import Posthog
            except ImportError:
                message = "Install the optional 'posthog' Python SDK to enable telemetry."
                if env.get("CEUNIA_ENVIRONMENT", "local") != "production":
                    warnings.warn(message, RuntimeWarning, stacklevel=2)
                return NoopTelemetrySink()
            client_factory = Posthog
        try:
            return cls(client_factory(api_key, host=host))
        except Exception:
            if env.get("CEUNIA_ENVIRONMENT", "local") != "production":
                warnings.warn("PostHog initialization failed; telemetry disabled.", RuntimeWarning, stacklevel=2)
            return NoopTelemetrySink()

    def capture(self, event: str, properties: Mapping[str, Any]) -> bool:
        try:
            safe_properties = validate_event(event, properties)
            self._client.capture(distinct_id=self._distinct_id, event=event, properties=safe_properties)
            return True
        except Exception:
            # Analytics must never stall or fail CEUNIA business operations.
            return False

    def flush(self) -> None:
        try:
            self._client.flush()
        except Exception:
            return None
