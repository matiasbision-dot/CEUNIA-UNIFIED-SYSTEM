"""Ed25519 verification against an explicitly trusted public-key registry.

The registry is supplied by the application as trusted configuration. This
module never loads private keys, creates keys, signs claims, contacts providers,
or persists trust state. Registry distribution/authentication and durable key
lifecycle remain deployment responsibilities.
"""
from __future__ import annotations

import base64
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from typing import Iterable, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


_REGISTRY_SCHEMA = "ceunia.trusted-ed25519-registry.v1"
_ALLOWED_STATUSES = {"ACTIVE", "ROTATED", "REVOKED"}


def _parse_time(value: object, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}_invalid_iso8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_timezone_required")
    return parsed.astimezone(timezone.utc)


@dataclass(frozen=True)
class TrustedEd25519Key:
    key_id: str
    issuer: str
    controller: str
    public_key_b64: str
    public_key_sha256: str
    status: str
    valid_from: str
    valid_until: str | None = None
    revoked_at: str | None = None
    successor_key_id: str | None = None


class Ed25519KeyRegistryVerifier:
    """Callable verifier compatible with verify_signed_approval's callback.

    Entries must come from an authenticated, administrator-controlled trust
    source. Unknown, rotated, revoked, expired, mismatched, malformed, or
    cryptographically invalid keys fail closed.
    """

    def __init__(
        self,
        entries: Iterable[TrustedEd25519Key | Mapping[str, object]],
        *,
        now: datetime | None = None,
    ) -> None:
        instant = now or datetime.now(timezone.utc)
        if instant.tzinfo is None or instant.utcoffset() is None:
            raise ValueError("now_timezone_required")
        self._fixed_now = instant.astimezone(timezone.utc) if now is not None else None
        self._keys: dict[str, tuple[TrustedEd25519Key, bytes]] = {}
        for raw in entries:
            entry = raw if isinstance(raw, TrustedEd25519Key) else TrustedEd25519Key(**raw)
            if not isinstance(entry.key_id, str) or not entry.key_id.strip():
                raise ValueError("key_id_required")
            if entry.key_id in self._keys:
                raise ValueError("duplicate_key_id")
            if entry.status not in _ALLOWED_STATUSES:
                raise ValueError("key_status_invalid")
            for field in ("issuer", "controller", "public_key_b64", "public_key_sha256"):
                value = getattr(entry, field)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"{field}_required")
            try:
                raw_key = base64.b64decode(entry.public_key_b64, validate=True)
            except (ValueError, TypeError) as exc:
                raise ValueError("public_key_encoding_invalid") from exc
            if len(raw_key) != 32:
                raise ValueError("ed25519_public_key_must_be_32_bytes")
            fingerprint = hashlib.sha256(raw_key).hexdigest()
            if fingerprint != entry.public_key_sha256:
                raise ValueError("public_key_fingerprint_mismatch")
            # Parse the key at registry load time, not during an external action.
            Ed25519PublicKey.from_public_bytes(raw_key)
            _parse_time(entry.valid_from, "valid_from")
            if entry.valid_until is not None:
                if _parse_time(entry.valid_until, "valid_until") <= _parse_time(entry.valid_from, "valid_from"):
                    raise ValueError("key_validity_window_invalid")
            if entry.revoked_at is not None:
                _parse_time(entry.revoked_at, "revoked_at")
            if entry.status == "REVOKED" and entry.revoked_at is None:
                raise ValueError("revoked_key_timestamp_required")
            if entry.status != "REVOKED" and entry.revoked_at is not None:
                raise ValueError("revocation_timestamp_status_mismatch")
            if entry.status == "ROTATED" and (
                not entry.successor_key_id or entry.successor_key_id == entry.key_id
            ):
                raise ValueError("rotated_key_successor_required")
            self._keys[entry.key_id] = (entry, raw_key)

    @classmethod
    def from_document(cls, document: Mapping[str, object], *, now: datetime | None = None) -> "Ed25519KeyRegistryVerifier":
        if not isinstance(document, Mapping) or document.get("schema") != _REGISTRY_SCHEMA:
            raise ValueError("registry_schema_unsupported")
        if document.get("version") != 1:
            raise ValueError("registry_version_unsupported")
        entries = document.get("keys")
        if not isinstance(entries, list):
            raise ValueError("registry_keys_must_be_list")
        return cls(entries, now=now)

    def __call__(self, key_id: str, message: bytes, signature: bytes) -> bool:
        if not isinstance(key_id, str) or key_id not in self._keys:
            raise ValueError("trusted_key_unknown")
        entry, raw_key = self._keys[key_id]
        if entry.status != "ACTIVE":
            raise ValueError("trusted_key_not_active")
        if _claim_field(message, "key_id") != key_id:
            raise ValueError("trusted_key_id_mismatch")
        instant = self._fixed_now or datetime.now(timezone.utc)
        issued = _parse_time(_claim_field(message, "issued_at"), "issued_at")
        expires = _parse_time(_claim_field(message, "expires_at"), "expires_at")
        if issued > instant or expires <= instant or expires <= issued:
            raise ValueError("claim_outside_key_verification_window")
        valid_from = _parse_time(entry.valid_from, "valid_from")
        valid_until = _parse_time(entry.valid_until, "valid_until") if entry.valid_until else None
        if issued < valid_from or (valid_until is not None and issued >= valid_until):
            raise ValueError("key_not_valid_at_claim_issuance")
        if valid_until is not None and instant >= valid_until:
            raise ValueError("trusted_key_expired_at_verification")
        if _claim_field(message, "issuer") != entry.issuer:
            raise ValueError("trusted_key_issuer_mismatch")
        if _claim_field(message, "controller") != entry.controller:
            raise ValueError("trusted_key_controller_mismatch")
        try:
            Ed25519PublicKey.from_public_bytes(raw_key).verify(signature, message)
        except InvalidSignature:
            return False
        return True


def _claim_field(message: bytes, field: str) -> object:
    try:
        payload = json.loads(message.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("signed_claim_payload_invalid") from exc
    if not isinstance(payload, dict):
        raise ValueError("signed_claim_payload_invalid")
    return payload.get(field)


def registry_document(entries: Iterable[TrustedEd25519Key | Mapping[str, object]]) -> dict[str, object]:
    """Return a JSON-ready versioned registry document; caller stores it securely."""
    normalized = []
    for entry in entries:
        if isinstance(entry, TrustedEd25519Key):
            normalized.append({
                "key_id": entry.key_id, "issuer": entry.issuer,
                "controller": entry.controller, "public_key_b64": entry.public_key_b64,
                "public_key_sha256": entry.public_key_sha256, "status": entry.status,
                "valid_from": entry.valid_from, "valid_until": entry.valid_until,
                "revoked_at": entry.revoked_at, "successor_key_id": entry.successor_key_id,
            })
        else:
            normalized.append(dict(entry))
    return {"schema": _REGISTRY_SCHEMA, "version": 1, "keys": normalized}
