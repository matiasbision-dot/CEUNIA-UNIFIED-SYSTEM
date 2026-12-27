"""CEUNIA Ω14: signed federation envelopes and explicit sharing consent.

This is a local policy prototype, not an authenticated network or key vault.
Private keys are caller-supplied and are never persisted by this module.
"""
from __future__ import annotations

import base64
import json
import sqlite3
import uuid
from datetime import datetime, timezone

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

PROTOCOL = "CEUNIA_OMEGA14_SIGNED_FEDERATION_V1"
SIGNED_FIELDS = (
    "protocol",
    "signer_id",
    "public_key",
    "recipient_id",
    "envelope_id",
    "created_at",
    "bundle",
)


def canonical(value: object) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_aware_timestamp(value: object) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp_required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("timestamp_invalid") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp_must_be_timezone_aware")
    return parsed.astimezone(timezone.utc)


def public_key_b64(private_key: Ed25519PrivateKey) -> str:
    raw = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return base64.b64encode(raw).decode("ascii")


def _signed_payload(envelope: dict) -> dict:
    return {field: envelope[field] for field in SIGNED_FIELDS}


def verify_envelope(
    envelope: object,
    trusted_keys: dict[str, str],
    revoked_signers: set[str] | None = None,
) -> dict:
    revoked_signers = revoked_signers or set()
    if not isinstance(envelope, dict) or envelope.get("protocol") != PROTOCOL:
        return {"valid": False, "reason": "unsupported_protocol"}

    signer = envelope.get("signer_id")
    recipient = envelope.get("recipient_id")
    envelope_id = envelope.get("envelope_id")
    if not isinstance(signer, str) or not signer.strip():
        return {"valid": False, "reason": "missing_signer"}
    if not isinstance(recipient, str) or not recipient.strip():
        return {"valid": False, "reason": "missing_recipient"}
    if not isinstance(envelope_id, str) or not envelope_id.strip():
        return {"valid": False, "reason": "missing_envelope_id"}
    try:
        parse_aware_timestamp(envelope.get("created_at"))
    except ValueError as exc:
        return {"valid": False, "reason": str(exc)}

    bundle = envelope.get("bundle")
    if not isinstance(bundle, dict) or not isinstance(bundle.get("events"), list):
        return {"valid": False, "reason": "invalid_bundle"}

    if signer in revoked_signers:
        return {"valid": False, "reason": "signer_revoked"}
    if not isinstance(trusted_keys, dict):
        return {"valid": False, "reason": "trusted_keys_invalid"}
    pinned = trusted_keys.get(signer)
    if not isinstance(pinned, str) or not pinned:
        return {"valid": False, "reason": "signer_not_trusted"}
    if pinned != envelope.get("public_key"):
        return {"valid": False, "reason": "public_key_pin_mismatch"}

    try:
        pub = Ed25519PublicKey.from_public_bytes(
            base64.b64decode(pinned, validate=True)
        )
        signature = base64.b64decode(envelope["signature"], validate=True)
        # Bind signer, recipient, envelope ID, timestamp and content to one signature.
        pub.verify(signature, canonical(_signed_payload(envelope)))
    except (ValueError, KeyError, InvalidSignature, TypeError):
        return {"valid": False, "reason": "signature_invalid"}

    return {
        "valid": True,
        "signer_id": signer,
        "recipient_id": recipient,
        "envelope_id": envelope_id,
        "source_id": bundle.get("source_id"),
        "events": len(bundle["events"]),
    }


class FederationTrust:
    def __init__(self, path: str = "ceunia_omega14_trust.sqlite3",
                 instance_id: str = "ceunia-instance"):
        if not isinstance(instance_id, str) or not instance_id.strip():
            raise ValueError("instance_id_required")
        self.instance_id = instance_id
        self.db = sqlite3.connect(path, timeout=10)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA busy_timeout=10000")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS consents(
          consent_id TEXT PRIMARY KEY, owner_id TEXT NOT NULL, recipient_id TEXT NOT NULL,
          event_types_json TEXT NOT NULL, granted_at TEXT NOT NULL,
          expires_at TEXT, revoked_at TEXT);
        CREATE TABLE IF NOT EXISTS trust_audit(
          audit_id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL,
          subject_id TEXT NOT NULL, occurred_at TEXT NOT NULL, detail TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS received_envelopes(
          envelope_id TEXT PRIMARY KEY, signer_id TEXT NOT NULL,
          recipient_id TEXT NOT NULL, received_at TEXT NOT NULL);
        """)
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    def grant_consent(self, consent_id: str, recipient_id: str,
                      event_types: list[str], expires_at: str | None = None) -> dict:
        if (not isinstance(consent_id, str) or not consent_id.strip()
                or not isinstance(recipient_id, str) or not recipient_id.strip()
                or recipient_id == self.instance_id):
            raise ValueError("invalid_consent_identity")
        if (not isinstance(event_types, list) or not event_types
                or any(not isinstance(item, str) or not item.strip() for item in event_types)):
            raise ValueError("explicit_event_types_required")
        normalized_types = sorted(set(item.strip() for item in event_types))
        if expires_at is not None:
            expiry = parse_aware_timestamp(expires_at)
            if expiry <= datetime.now(timezone.utc):
                raise ValueError("consent_expiry_must_be_future")
            expires_at = expiry.isoformat()
        with self.db:
            self.db.execute(
                "INSERT INTO consents VALUES(?,?,?,?,?,?,NULL)",
                (consent_id, self.instance_id, recipient_id,
                 json.dumps(normalized_types), utcnow(), expires_at),
            )
            self._audit("CONSENT_GRANTED", recipient_id, {
                "consent_id": consent_id, "event_types": normalized_types
            })
        return {
            "consent_id": consent_id,
            "owner_id": self.instance_id,
            "recipient_id": recipient_id,
            "event_types": normalized_types,
            "expires_at": expires_at,
        }

    def revoke_consent(self, consent_id: str) -> dict:
        row = self.db.execute(
            "SELECT recipient_id, revoked_at FROM consents "
            "WHERE consent_id=? AND owner_id=?",
            (consent_id, self.instance_id),
        ).fetchone()
        if not row:
            raise KeyError(consent_id)
        if row[1]:
            return {"revoked": False, "reason": "already_revoked"}
        with self.db:
            self.db.execute(
                "UPDATE consents SET revoked_at=? WHERE consent_id=? AND owner_id=?",
                (utcnow(), consent_id, self.instance_id),
            )
            self._audit("CONSENT_REVOKED", row[0], {"consent_id": consent_id})
        return {"revoked": True, "consent_id": consent_id}

    def allowed_event_types(self, recipient_id: str) -> set[str]:
        rows = self.db.execute(
            """SELECT event_types_json, expires_at FROM consents
               WHERE owner_id=? AND recipient_id=? AND revoked_at IS NULL""",
            (self.instance_id, recipient_id),
        ).fetchall()
        allowed: set[str] = set()
        now = datetime.now(timezone.utc)
        for types_json, expires in rows:
            if expires:
                try:
                    if parse_aware_timestamp(expires) <= now:
                        continue
                except ValueError:
                    continue
            try:
                decoded = json.loads(types_json)
            except (TypeError, json.JSONDecodeError):
                continue
            if isinstance(decoded, list):
                allowed.update(item for item in decoded if isinstance(item, str))
        return allowed

    def sign_bundle(self, bundle: dict, recipient_id: str,
                    private_key: Ed25519PrivateKey, role: str = "owner") -> dict:
        if role != "owner":
            raise PermissionError("only_owner_can_sign_shared_bundle")
        if not isinstance(private_key, Ed25519PrivateKey):
            raise TypeError("Ed25519_private_key_required")
        if not isinstance(bundle, dict) or not isinstance(bundle.get("events"), list):
            raise ValueError("bundle_with_events_required")
        if bundle.get("source_id") != self.instance_id:
            raise ValueError("bundle_source_must_match_signing_instance")
        if not isinstance(recipient_id, str) or not recipient_id.strip():
            raise ValueError("recipient_id_required")

        allowed = self.allowed_event_types(recipient_id)
        filtered = [
            event for event in bundle["events"]
            if isinstance(event, dict) and event.get("event_type") in allowed
        ]
        unsigned = {
            "protocol": PROTOCOL,
            "signer_id": self.instance_id,
            "public_key": public_key_b64(private_key),
            "recipient_id": recipient_id,
            "envelope_id": uuid.uuid4().hex,
            "created_at": utcnow(),
            "bundle": {
                "protocol": bundle.get("protocol"),
                "source_id": bundle.get("source_id"),
                "events": filtered,
            },
        }
        unsigned["signature"] = base64.b64encode(
            private_key.sign(canonical(unsigned))
        ).decode("ascii")
        self._audit("BUNDLE_SIGNED", recipient_id, {
            "envelope_id": unsigned["envelope_id"],
            "events_shared": len(filtered),
        })
        return unsigned

    def verify_incoming(self, envelope: object, trusted_keys: dict[str, str],
                        revoked_signers: set[str] | None = None) -> dict:
        result = verify_envelope(envelope, trusted_keys, revoked_signers)
        if not result["valid"]:
            signer = envelope.get("signer_id", "unknown") if isinstance(envelope, dict) else "unknown"
            self._audit("BUNDLE_REJECTED", str(signer), result)
            return result
        if result["recipient_id"] != self.instance_id:
            signer_id = result["signer_id"]
            rejected = {"valid": False, "reason": "recipient_mismatch"}
            self._audit("BUNDLE_REJECTED", signer_id, rejected)
            return rejected
        try:
            with self.db:
                self.db.execute(
                    "INSERT INTO received_envelopes VALUES(?,?,?,?)",
                    (result["envelope_id"], result["signer_id"],
                     result["recipient_id"], utcnow()),
                )
        except sqlite3.IntegrityError:
            result = {"valid": False, "reason": "duplicate_envelope"}
            self._audit("BUNDLE_REJECTED", str(envelope["signer_id"]), result)
            return result
        self._audit("BUNDLE_VERIFIED", result["signer_id"], {
            "envelope_id": result["envelope_id"], "events": result["events"]
        })
        return result

    def _audit(self, action: str, subject: str, detail: dict) -> None:
        with self.db:
            self.db.execute(
                "INSERT INTO trust_audit(action,subject_id,occurred_at,detail) "
                "VALUES(?,?,?,?)",
                (action, subject, utcnow(), json.dumps(detail, sort_keys=True)),
            )
