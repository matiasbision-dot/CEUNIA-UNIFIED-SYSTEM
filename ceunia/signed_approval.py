"""Fail-closed signed approval claim contract for CEUNIA Runtime Omega.

This module validates claim structure and delegates cryptographic verification to
an explicitly supplied trusted verifier. It ships no key store, cryptographic
implementation, key custody, revocation service, or provider integration.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import base64
import hashlib
import json
from typing import Callable, Mapping


_REQUIRED_TEXT = (
    "issuer", "controller", "principal", "approval_id", "task_id",
    "provider_id", "capability", "resource", "scope", "nonce", "key_id",
    "task_digest",
)
CLAIM_VERSION = 1


def _utc(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}_invalid_iso8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_timezone_required")
    return parsed.astimezone(timezone.utc)


def canonical_json(value: Mapping[str, object]) -> bytes:
    """Canonical UTF-8 JSON used as the signed message."""
    return json.dumps(
        dict(value), sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")


@dataclass(frozen=True)
class SignedApprovalClaim:
    issuer: str
    controller: str
    principal: str
    approval_id: str
    task_id: str
    provider_id: str
    capability: str
    resource: str
    scope: str
    issued_at: str
    expires_at: str
    nonce: str
    key_id: str
    task_digest: str
    signature_b64: str
    version: int = CLAIM_VERSION

    def unsigned_payload(self) -> dict[str, object]:
        return {
            "version": self.version,
            "issuer": self.issuer,
            "controller": self.controller,
            "principal": self.principal,
            "approval_id": self.approval_id,
            "task_id": self.task_id,
            "provider_id": self.provider_id,
            "capability": self.capability,
            "resource": self.resource,
            "scope": self.scope,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
            "nonce": self.nonce,
            "key_id": self.key_id,
            "task_digest": self.task_digest,
        }

    def signing_bytes(self) -> bytes:
        return canonical_json(self.unsigned_payload())

    def fingerprint(self) -> str:
        return hashlib.sha256(self.signing_bytes()).hexdigest()


@dataclass(frozen=True)
class ApprovalExpectation:
    issuer: str
    controller: str
    principal: str
    task_id: str
    provider_id: str
    capability: str
    resource: str
    scope: str
    task_digest: str


# A trusted adapter must resolve key_id against an authenticated public-key
# registry, enforce key status/rotation/revocation, and verify the signature.
# The callback returns True only for a valid signature under that trusted key.
SignatureVerifier = Callable[[str, bytes, bytes], bool]


def verify_signed_approval(
    claim: SignedApprovalClaim,
    *,
    expected: ApprovalExpectation,
    verifier: SignatureVerifier,
    now: datetime | None = None,
) -> str:
    """Validate claim binding and delegate signature verification; fail closed.

    Returns the canonical claim SHA-256 fingerprint. This function does not
    consume replay identifiers and must run before a durable replay-store
    consume operation, which in turn must precede any external side effect.
    """
    if not isinstance(claim, SignedApprovalClaim):
        raise ValueError("claim_type_invalid")
    if not callable(verifier):
        raise ValueError("trusted_signature_verifier_required")
    if claim.version != CLAIM_VERSION:
        raise ValueError("claim_version_unsupported")
    for field in _REQUIRED_TEXT:
        value = getattr(claim, field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field}_required")
    if not isinstance(claim.signature_b64, str) or not claim.signature_b64.strip():
        raise ValueError("signature_required")
    if len(claim.task_digest) != 64 or any(c not in "0123456789abcdef" for c in claim.task_digest):
        raise ValueError("task_digest_must_be_lowercase_sha256")
    if not isinstance(expected, ApprovalExpectation):
        raise ValueError("expectation_type_invalid")

    issued = _utc(claim.issued_at, "issued_at")
    expires = _utc(claim.expires_at, "expires_at")
    instant = now or datetime.now(timezone.utc)
    if not isinstance(instant, datetime):
        raise ValueError("now_datetime_required")
    if instant.tzinfo is None or instant.utcoffset() is None:
        raise ValueError("now_timezone_required")
    instant = instant.astimezone(timezone.utc)
    if expires <= issued:
        raise ValueError("claim_expiry_must_follow_issue")
    if issued > instant:
        raise ValueError("claim_not_yet_valid")
    if expires <= instant:
        raise ValueError("claim_expired")

    bindings = {
        "issuer": expected.issuer,
        "controller": expected.controller,
        "principal": expected.principal,
        "task_id": expected.task_id,
        "provider_id": expected.provider_id,
        "capability": expected.capability,
        "resource": expected.resource,
        "scope": expected.scope,
        "task_digest": expected.task_digest,
    }
    for field, wanted in bindings.items():
        if not isinstance(wanted, str) or not wanted.strip():
            raise ValueError(f"expected_{field}_required")
        if getattr(claim, field) != wanted:
            raise ValueError(f"claim_{field}_mismatch")
    try:
        signature = base64.b64decode(claim.signature_b64, validate=True)
    except (ValueError, TypeError) as exc:
        raise ValueError("signature_encoding_invalid") from exc
    if not signature:
        raise ValueError("signature_empty")

    try:
        valid = verifier(claim.key_id, claim.signing_bytes(), signature)
    except Exception as exc:
        raise ValueError("signature_verification_failed_closed") from exc
    if valid is not True:
        raise ValueError("signature_invalid")
    return claim.fingerprint()
