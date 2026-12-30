"""Append-only, fail-closed consent registry for Neogenesis Ω³.

This module records scoped consent grants and revocations on the existing Ω12
ledger. Identity proof is verified by an injected trusted verifier; this module
does not claim to authenticate people or manage cryptographic keys itself.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from typing import Callable, Mapping
import uuid

from .living_memory_engine import LivingMemoryEngine

GRANT_EVENT = "NEOGENESIS_CONSENT_GRANTED"
REVOKE_EVENT = "NEOGENESIS_CONSENT_REVOKED"
SCHEMA = "CEUNIA_NEOGENESIS_CONSENT_V1"


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def _required(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{field}_required_and_trimmed")
    return value


def _instant(value: str, field: str) -> datetime:
    _required(value, field)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}_must_be_iso8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_must_include_timezone")
    return parsed.astimezone(timezone.utc)


class ConsentRegistry:
    """Consent ledger with external identity/attestation verification.

    The verifier receives (action, canonical_payload, proof) and must return
    True only after checking the proof against an independently trusted identity
    and key policy. No verifier means no grants or revocations can be written.
    """

    def __init__(
        self,
        memory_engine: LivingMemoryEngine,
        *,
        attestation_verifier: Callable[[str, Mapping, str], bool] | None = None,
        verifier_id: str = "unconfigured",
    ):
        if not isinstance(memory_engine, LivingMemoryEngine):
            raise ValueError("memory_engine_must_be_LivingMemoryEngine")
        if attestation_verifier is not None and not callable(attestation_verifier):
            raise ValueError("attestation_verifier_must_be_callable")
        self.memory_engine = memory_engine
        self.ledger = memory_engine.ledger
        self.attestation_verifier = attestation_verifier
        self.verifier_id = _required(verifier_id, "verifier_id")

    def _verify_attestation(self, action: str, payload: Mapping, proof: str) -> str:
        proof = _required(proof, "attestation_proof")
        if self.attestation_verifier is None:
            raise PermissionError("trusted_attestation_verifier_not_configured")
        try:
            accepted = self.attestation_verifier(action, dict(payload), proof)
        except Exception as exc:
            raise PermissionError("attestation_verification_failed") from exc
        if accepted is not True:
            raise PermissionError("attestation_rejected")
        return hashlib.sha256(proof.encode("utf-8")).hexdigest()

    def grant(
        self,
        *,
        subject_ref: str,
        scope: str,
        valid_from: str,
        valid_until: str,
        principal_ref: str,
        evidence_ref: str,
        attestation_proof: str,
        grant_id: str | None = None,
    ) -> dict:
        subject_ref = _required(subject_ref, "subject_ref")
        scope = _required(scope, "scope")
        principal_ref = _required(principal_ref, "principal_ref")
        evidence_ref = _required(evidence_ref, "evidence_ref")
        start, end = _instant(valid_from, "valid_from"), _instant(valid_until, "valid_until")
        if end <= start:
            raise ValueError("consent_validity_window_must_be_positive")
        grant_id = _required(grant_id, "grant_id") if grant_id else str(uuid.uuid4())
        payload = {
            "schema": SCHEMA, "grant_id": grant_id, "subject_ref": subject_ref,
            "scope": scope, "valid_from": start.isoformat().replace("+00:00", "Z"),
            "valid_until": end.isoformat().replace("+00:00", "Z"),
            "principal_ref": principal_ref, "evidence_ref": evidence_ref,
            "verifier_id": self.verifier_id,
        }
        digest = self._verify_attestation("grant", payload, attestation_proof)
        record = {**payload, "attestation_digest": digest}
        event_id = f"neogenesis-consent-grant:{grant_id}"
        try:
            existing = self.ledger.read(event_id)
        except KeyError:
            self.ledger.append(event_id, GRANT_EVENT, record)
            return {**record, "event_id": event_id, "already_recorded": False}
        if existing.get("payload") != record:
            raise RuntimeError("consent_grant_id_conflict")
        return {**record, "event_id": event_id, "already_recorded": True}

    def revoke(
        self,
        grant_id: str,
        *,
        revoked_at: str,
        revoker_ref: str,
        reason_code: str,
        evidence_ref: str,
        attestation_proof: str,
    ) -> dict:
        grant_id = _required(grant_id, "grant_id")
        revoked = _instant(revoked_at, "revoked_at")
        revoker_ref = _required(revoker_ref, "revoker_ref")
        reason_code = _required(reason_code, "reason_code")
        evidence_ref = _required(evidence_ref, "evidence_ref")
        grant_event_id = f"neogenesis-consent-grant:{grant_id}"
        try:
            grant_event = self.ledger.read(grant_event_id)
        except KeyError as exc:
            raise KeyError("consent_grant_not_found") from exc
        grant = grant_event.get("payload")
        if not isinstance(grant, Mapping) or grant.get("schema") != SCHEMA:
            raise RuntimeError("invalid_consent_grant_record")
        payload = {
            "schema": SCHEMA, "grant_id": grant_id,
            "subject_ref": grant["subject_ref"], "scope": grant["scope"],
            "revoked_at": revoked.isoformat().replace("+00:00", "Z"),
            "revoker_ref": revoker_ref, "reason_code": reason_code,
            "evidence_ref": evidence_ref, "verifier_id": self.verifier_id,
        }
        digest = self._verify_attestation("revoke", payload, attestation_proof)
        record = {**payload, "attestation_digest": digest}
        event_id = f"neogenesis-consent-revoke:{grant_id}"
        try:
            existing = self.ledger.read(event_id)
        except KeyError:
            self.ledger.append(event_id, REVOKE_EVENT, record)
            return {**record, "event_id": event_id, "already_recorded": False}
        if existing.get("payload") != record:
            raise RuntimeError("consent_revocation_conflict")
        return {**record, "event_id": event_id, "already_recorded": True}

    def authorize(self, subject_ref: str, scope: str, *, at: str) -> dict:
        subject_ref = _required(subject_ref, "subject_ref")
        scope = _required(scope, "scope")
        instant = _instant(at, "at")
        rows = self.ledger.db.execute(
            "SELECT event_id,event_type FROM events WHERE event_type IN (?,?) ORDER BY seq",
            (GRANT_EVENT, REVOKE_EVENT),
        ).fetchall()
        grants = {}
        revoked_at = {}
        for event_id, event_type in rows:
            payload = self.ledger.read(event_id).get("payload")
            if not isinstance(payload, Mapping) or payload.get("schema") != SCHEMA:
                raise RuntimeError("invalid_consent_ledger_record")
            if event_type == GRANT_EVENT:
                grants[payload["grant_id"]] = payload
            else:
                revoked_at[payload["grant_id"]] = _instant(
                    payload["revoked_at"], "revoked_at"
                )
        active = []
        for grant_id, grant in grants.items():
            # A withdrawal is prospective: it blocks authorization at and
            # after revoked_at, but does not rewrite historical authorization.
            if (grant.get("subject_ref") != subject_ref
                    or (grant_id in revoked_at and instant >= revoked_at[grant_id])):
                continue
            if grant.get("scope") != scope:
                continue
            start = _instant(grant["valid_from"], "valid_from")
            end = _instant(grant["valid_until"], "valid_until")
            if start <= instant < end:
                active.append(grant_id)
        return {
            "authorized": bool(active),
            "subject_ref": subject_ref,
            "scope": scope,
            "at": instant.isoformat().replace("+00:00", "Z"),
            "active_grant_ids": tuple(sorted(active)),
            "policy": "EXACT_SCOPE_VALIDITY_AND_REVOCATION",
        }

    def verify(self) -> dict:
        base = self.ledger.verify()
        rows = self.ledger.db.execute(
            "SELECT event_id,event_type FROM events WHERE event_type IN (?,?) ORDER BY seq",
            (GRANT_EVENT, REVOKE_EVENT),
        ).fetchall()
        grants, revoked = set(), set()
        for event_id, event_type in rows:
            record = self.ledger.read(event_id)
            payload = record.get("payload")
            if not isinstance(payload, Mapping) or payload.get("schema") != SCHEMA:
                return {**base, "valid": False, "consent_valid": False,
                        "reason": "invalid_consent_ledger_record"}
            if event_type == GRANT_EVENT:
                grants.add(payload.get("grant_id"))
            else:
                grant_id = payload.get("grant_id")
                if grant_id not in grants:
                    return {**base, "valid": False, "consent_valid": False,
                            "reason": "revocation_without_prior_grant"}
                if grant_id in revoked:
                    return {**base, "valid": False, "consent_valid": False,
                            "reason": "duplicate_revocation"}
                try:
                    revoked_at = _instant(payload.get("revoked_at"), "revoked_at")
                    grant_record = self.ledger.read(
                        f"neogenesis-consent-grant:{grant_id}"
                    ).get("payload", {})
                    granted_at = _instant(grant_record.get("valid_from"), "valid_from")
                except (TypeError, ValueError, KeyError):
                    return {**base, "valid": False, "consent_valid": False,
                            "reason": "invalid_revocation_timestamp"}
                if revoked_at < granted_at:
                    return {**base, "valid": False, "consent_valid": False,
                            "reason": "revocation_precedes_grant"}
                revoked.add(grant_id)
        return {**base, "valid": base.get("valid") is True,
                "consent_valid": True, "grants": len(grants),
                "revocations": len(revoked),
                "identity_assurance": "DELEGATED_TO_CONFIGURED_VERIFIER"}
