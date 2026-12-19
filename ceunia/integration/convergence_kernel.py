"""CEUNIA convergence kernel: shared, fail-closed module admission contract.

This module evaluates whether a declared module is eligible for dispatch.
It never dispatches work, executes handlers, grants authority, verifies
cryptographic identities, or persists evidence. Integrations must provide
those capabilities through separately reviewed adapters.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum, IntEnum
import re
from typing import Mapping


class Maturity(IntEnum):
    PROPOSED = 0
    IMPLEMENTED = 1
    TESTED = 2
    VALIDATED = 3
    OPERATIONAL = 4


class Effect(str, Enum):
    PURE = "PURE"
    LOCAL_WRITE = "LOCAL_WRITE"
    EXTERNAL_READ = "EXTERNAL_READ"
    EXTERNAL_WRITE = "EXTERNAL_WRITE"


class EvidenceStatus(str, Enum):
    UNKNOWN = "UNKNOWN"
    PROVISIONAL = "PROVISIONAL"
    VERIFIED = "VERIFIED"
    NEGATIVE = "NEGATIVE"
    NULL = "NULL"
    INCONCLUSIVE = "INCONCLUSIVE"


class Recommendation(str, Enum):
    CONTINUE = "CONTINUE"
    TRANSFORM = "TRANSFORM"
    WAIT = "WAIT"
    REJECT = "REJECT"


_SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")


def _aware(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)


@dataclass(frozen=True)
class EvidenceRef:
    evidence_id: str
    status: EvidenceStatus
    source_commit: str | None = None
    artifact_digest: str | None = None
    scope: str = "unspecified"

    def validate(self) -> None:
        if not isinstance(self.status, EvidenceStatus):
            raise ValueError("invalid_evidence_status")
        if (not isinstance(self.evidence_id, str) or not self.evidence_id.strip()
                or not isinstance(self.scope, str) or not self.scope.strip()):
            raise ValueError("evidence_id_and_scope_required")
        if self.source_commit is not None and (
            not isinstance(self.source_commit, str) or not _SHA_RE.fullmatch(self.source_commit)
        ):
            raise ValueError("invalid_evidence_source_commit")
        if self.artifact_digest is not None and not _DIGEST_RE.fullmatch(self.artifact_digest):
            raise ValueError("invalid_evidence_artifact_digest")


@dataclass(frozen=True)
class ModuleManifest:
    module_id: str
    version: str
    maturity: Maturity
    effect: Effect
    domains: frozenset[str]
    declared_scopes: frozenset[str]
    source_commit: str
    input_schema: str
    output_schema: str
    enabled: bool = False
    evidence: tuple[EvidenceRef, ...] = ()

    def validate(self) -> None:
        for name, value in (
            ("module_id", self.module_id), ("version", self.version),
            ("input_schema", self.input_schema), ("output_schema", self.output_schema),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_required")
        if not isinstance(self.maturity, Maturity) or not isinstance(self.effect, Effect):
            raise ValueError("invalid_module_maturity_or_effect")
        if not isinstance(self.enabled, bool):
            raise ValueError("module_enabled_must_be_boolean")
        if not isinstance(self.source_commit, str) or not _SHA_RE.fullmatch(self.source_commit):
            raise ValueError("source_commit_must_be_git_sha")
        if not isinstance(self.domains, frozenset) or not self.domains:
            raise ValueError("at_least_one_domain_required")
        if not isinstance(self.declared_scopes, frozenset):
            raise ValueError("declared_scopes_must_be_frozenset")
        if any(not isinstance(item, str) or not item.strip()
               for item in self.domains | self.declared_scopes):
            raise ValueError("empty_or_invalid_domain_or_scope")
        if not isinstance(self.evidence, tuple):
            raise ValueError("evidence_must_be_tuple")
        for item in self.evidence:
            if not isinstance(item, EvidenceRef):
                raise ValueError("invalid_evidence_reference")
            item.validate()


@dataclass(frozen=True)
class WorkRequest:
    request_id: str
    module_id: str
    domain: str
    required_scope: str
    requested_by: str
    payload_sha256: str
    created_at: datetime
    correlation_id: str

    def validate(self) -> None:
        if any(not isinstance(value, str) or not value.strip() for value in (
            self.request_id, self.module_id, self.domain, self.required_scope,
            self.requested_by, self.correlation_id,
        )):
            raise ValueError("request_identifiers_and_scope_required")
        if not _DIGEST_RE.fullmatch(self.payload_sha256):
            raise ValueError("payload_sha256_must_be_64_lowercase_hex")
        _aware(self.created_at, "created_at")


@dataclass(frozen=True)
class ExecutionGrant:
    """A locally supplied grant assertion, not a cryptographic credential."""

    grant_id: str
    principal: str
    module_id: str
    scopes: frozenset[str]
    issued_at: datetime
    expires_at: datetime
    nonce: str

    def validate(self) -> None:
        if any(not isinstance(value, str) or not value.strip() for value in (
            self.grant_id, self.principal, self.module_id, self.nonce,
        )):
            raise ValueError("grant_identifiers_required")
        if (not isinstance(self.scopes, frozenset) or not self.scopes
                or any(not isinstance(scope, str) or not scope.strip() for scope in self.scopes)):
            raise ValueError("grant_scopes_required")
        issued = _aware(self.issued_at, "grant_issued_at")
        expires = _aware(self.expires_at, "grant_expires_at")
        if expires <= issued:
            raise ValueError("grant_expiry_must_follow_issue")


@dataclass(frozen=True)
class AdmissionDecision:
    recommendation: Recommendation
    dispatch_eligible: bool
    execution_authorized: bool
    reasons: tuple[str, ...]
    policy_version: str = "CEUNIA-ADMISSION-1.0"


def evaluate_admission(
    manifest: ModuleManifest,
    request: WorkRequest,
    *,
    grant: ExecutionGrant | None = None,
    now: datetime | None = None,
    minimum_maturity: Maturity = Maturity.TESTED,
) -> AdmissionDecision:
    """Evaluate a module/request pair without executing or mutating anything.

    Pure computations can be eligible without an execution grant. Any declared
    write or external effect requires a scoped, current grant. The grant is only
    structurally checked here; a trusted identity/authorization service must
    authenticate its issuer and enforce nonce replay protection in production.
    """
    reasons: list[str] = []
    if not isinstance(minimum_maturity, Maturity):
        return AdmissionDecision(
            Recommendation.REJECT, False, False, ("invalid_minimum_maturity",)
        )

    try:
        current = _aware(now or datetime.now(timezone.utc), "now")
        manifest.validate()
        request.validate()
    except (TypeError, ValueError) as exc:
        return AdmissionDecision(Recommendation.REJECT, False, False, (str(exc),))

    if request.module_id != manifest.module_id:
        reasons.append("module_id_mismatch")
    if not manifest.enabled:
        reasons.append("module_disabled")
    if manifest.maturity < minimum_maturity:
        reasons.append("module_below_minimum_maturity")
    if request.domain not in manifest.domains:
        reasons.append("domain_not_supported")
    if request.required_scope not in manifest.declared_scopes:
        reasons.append("scope_not_declared")

    if reasons:
        return AdmissionDecision(Recommendation.REJECT, False, False, tuple(reasons))

    if manifest.effect == Effect.PURE:
        return AdmissionDecision(Recommendation.CONTINUE, True, False, ("pure_effect_no_grant_required",))

    if grant is None:
        return AdmissionDecision(Recommendation.WAIT, False, False, ("explicit_execution_grant_required",))

    try:
        grant.validate()
    except (TypeError, ValueError) as exc:
        return AdmissionDecision(Recommendation.REJECT, False, False, (str(exc),))

    issued = _aware(grant.issued_at, "grant_issued_at")
    expires = _aware(grant.expires_at, "grant_expires_at")
    if grant.principal != request.requested_by:
        reasons.append("grant_principal_mismatch")
    if grant.module_id != manifest.module_id:
        reasons.append("grant_module_mismatch")
    if request.required_scope not in grant.scopes:
        reasons.append("grant_scope_missing")
    if current < issued:
        reasons.append("grant_not_yet_valid")
    if current >= expires:
        reasons.append("grant_expired")

    if reasons:
        return AdmissionDecision(Recommendation.REJECT, False, False, tuple(reasons))

    return AdmissionDecision(
        Recommendation.CONTINUE, True, True, ("scoped_grant_structurally_valid",)
    )


def evidence_summary(items: tuple[EvidenceRef, ...]) -> Mapping[str, int]:
    """Count evidence states without collapsing negative/null/unknown outcomes."""
    counts = {status.value: 0 for status in EvidenceStatus}
    for item in items:
        if not isinstance(item, EvidenceRef):
            raise ValueError("evidence_summary_requires_evidence_refs")
        item.validate()
        counts[item.status.value] += 1
    return counts
