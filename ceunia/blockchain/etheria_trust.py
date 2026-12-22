"""Etheria Trust Ω: fail-closed identity and provenance state transitions.

This module is an adapter boundary, not a cryptographic implementation.
It never handles private keys, signs messages, calls RPC, or submits attestations.
A status can advance only when an injected verifier returns a structured,
scope-matching verification result. Production verifiers must independently
validate signatures/EAS data and must not trust caller-provided booleans.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable, Mapping
from typing import Any

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")
_STATES = {"DECLARED", "AUTHENTICATED", "VERIFIED", "REVOKED", "UNKNOWN"}


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def identity_digest(identity_id: str, controller: str, public_key_fingerprint: str) -> str:
    """Create a stable identity subject digest; fingerprint is public metadata, not a key."""
    for field, value in (("identity_id", identity_id), ("controller", controller),
                         ("public_key_fingerprint", public_key_fingerprint)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field}_required")
    if not _ADDRESS.fullmatch(controller):
        raise ValueError("controller_must_be_ethereum_address")
    fingerprint = public_key_fingerprint.lower()
    if not _SHA256.fullmatch(fingerprint):
        raise ValueError("public_key_fingerprint_must_be_sha256")
    payload = {"identity_id": identity_id.strip(), "controller": controller.lower(),
               "public_key_fingerprint": fingerprint}
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def declare_identity(*, identity_id: str, controller: str,
                     public_key_fingerprint: str, evidence_hash: str | None = None) -> dict[str, Any]:
    """Create a DECLARED record. Caller claims are never elevated here."""
    subject = identity_digest(identity_id, controller, public_key_fingerprint)
    if evidence_hash is not None and (not isinstance(evidence_hash, str) or not _SHA256.fullmatch(evidence_hash.lower())):
        raise ValueError("evidence_hash_must_be_sha256")
    record = {
        "schema": "etheria.trust.identity.v1",
        "identity_id": identity_id.strip(),
        "controller": controller.lower(),
        "public_key_fingerprint": public_key_fingerprint.lower(),
        "subject_id": subject,
        "evidence_hash": evidence_hash.lower() if evidence_hash else None,
        "status": "DECLARED",
        "authentication": None,
        "attestation": None,
        "revocation": None,
        "history": [{"from": None, "to": "DECLARED", "reason": "identity_claim_recorded"}],
    }
    record["record_sha256"] = _record_hash(record)
    return record


def _record_hash(record: Mapping[str, Any]) -> str:
    payload = {k: v for k, v in record.items() if k != "record_sha256"}
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def verify_record_integrity(record: Mapping[str, Any]) -> bool:
    if not isinstance(record, Mapping) or record.get("schema") != "etheria.trust.identity.v1":
        raise ValueError("unsupported_identity_record")
    expected = record.get("record_sha256")
    return isinstance(expected, str) and _SHA256.fullmatch(expected) is not None and _record_hash(record) == expected


def _copy_valid_record(record: Mapping[str, Any]) -> dict[str, Any]:
    if not verify_record_integrity(record):
        raise ValueError("identity_record_integrity_failed")
    result = json.loads(canonical_json(record))
    status = result.get("status")
    if status not in _STATES:
        raise ValueError("identity_status_invalid")
    if status in {"AUTHENTICATED", "VERIFIED", "REVOKED"} and not isinstance(result.get("authentication"), Mapping):
        raise ValueError("authentication_proof_missing")
    if status in {"VERIFIED", "REVOKED"} and not isinstance(result.get("attestation"), Mapping):
        raise ValueError("attestation_proof_missing")
    if status == "REVOKED" and not isinstance(result.get("revocation"), Mapping):
        raise ValueError("revocation_proof_missing")
    if status == "REVOKED":
        raise ValueError("identity_is_revoked")
    return result


def _verification_result(result: Any, *, required: tuple[str, ...]) -> dict[str, Any]:
    if not isinstance(result, Mapping) or result.get("verified") is not True:
        raise ValueError("verification_failed")
    for key in required:
        value = result.get(key)
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError(f"verification_{key}_missing")
    return dict(result)


def authenticate_identity(record: Mapping[str, Any], *, challenge: str, signature: str,
                          verifier: Callable[..., Mapping[str, Any]]) -> dict[str, Any]:
    """Advance DECLARED→AUTHENTICATED only after a trusted signature verifier confirms scope."""
    current = _copy_valid_record(record)
    if current["status"] != "DECLARED":
        raise ValueError("authentication_requires_declared_state")
    if not isinstance(challenge, str) or len(challenge) < 32:
        raise ValueError("challenge_must_be_unpredictable_and_at_least_32_chars")
    if not isinstance(signature, str) or not signature.strip():
        raise ValueError("signature_required")
    if not callable(verifier):
        raise ValueError("trusted_signature_verifier_required")
    result = _verification_result(verifier(
        subject_id=current["subject_id"], controller=current["controller"],
        public_key_fingerprint=current["public_key_fingerprint"],
        challenge=challenge, signature=signature,
    ), required=("algorithm", "key_fingerprint", "verification_id"))
    if result["key_fingerprint"].lower() != current["public_key_fingerprint"]:
        raise ValueError("signature_key_fingerprint_mismatch")
    current["authentication"] = {
        "algorithm": result["algorithm"],
        "key_fingerprint": result["key_fingerprint"].lower(),
        "verification_id": result["verification_id"],
        "challenge_sha256": hashlib.sha256(challenge.encode("utf-8")).hexdigest(),
    }
    current["status"] = "AUTHENTICATED"
    current["history"].append({"from": "DECLARED", "to": "AUTHENTICATED",
                               "reason": "signature_verified_by_trusted_adapter"})
    current["record_sha256"] = _record_hash(current)
    return current


def verify_identity_attestation(record: Mapping[str, Any], *, attestation_uid: str,
                                 eas_verifier: Callable[..., Mapping[str, Any]]) -> dict[str, Any]:
    """Advance AUTHENTICATED→VERIFIED only after an independent EAS verifier validates the attestation."""
    current = _copy_valid_record(record)
    if current["status"] != "AUTHENTICATED":
        raise ValueError("eas_verification_requires_authenticated_state")
    if not isinstance(attestation_uid, str) or not attestation_uid.strip():
        raise ValueError("attestation_uid_required")
    if not callable(eas_verifier):
        raise ValueError("trusted_eas_verifier_required")
    result = _verification_result(eas_verifier(
        uid=attestation_uid, subject_id=current["subject_id"],
        controller=current["controller"], evidence_hash=current["evidence_hash"],
    ), required=("schema_uid", "attester", "chain_id", "transaction_hash", "block_number", "controller"))
    if not _ADDRESS.fullmatch(result["attester"]):
        raise ValueError("eas_attester_invalid")
    if result["attester"].lower() != current["controller"]:
        raise ValueError("eas_attester_must_match_controller")
    if result.get("revoked") is not False or result.get("confirmed") is not True:
        raise ValueError("eas_attestation_not_confirmed_or_revoked")
    if result.get("subject_id") != current["subject_id"]:
        raise ValueError("eas_subject_mismatch")
    if not isinstance(result.get("controller"), str) or result["controller"].lower() != current["controller"]:
        raise ValueError("eas_controller_mismatch")
    if isinstance(result["chain_id"], bool) or not isinstance(result["chain_id"], int) or result["chain_id"] <= 0:
        raise ValueError("eas_chain_id_invalid")
    if not _SHA256.fullmatch(result["transaction_hash"].removeprefix("0x").lower()):
        raise ValueError("eas_transaction_hash_invalid")
    current["attestation"] = {
        "service": "EAS", "uid": attestation_uid, "schema_uid": result["schema_uid"],
        "attester": result["attester"].lower(), "chain_id": result["chain_id"],
        "transaction_hash": result["transaction_hash"], "block_number": result["block_number"],
        "confirmed": True, "revoked": False,
    }
    current["status"] = "VERIFIED"
    current["history"].append({"from": "AUTHENTICATED", "to": "VERIFIED",
                               "reason": "eas_attestation_independently_verified"})
    current["record_sha256"] = _record_hash(current)
    return current


def revoke_identity(record: Mapping[str, Any], *, revocation_uid: str,
                    revocation_verifier: Callable[..., Mapping[str, Any]]) -> dict[str, Any]:
    """Advance an existing identity to REVOKED only after external revocation is verified."""
    current = _copy_valid_record(record)
    if current["status"] != "VERIFIED":
        raise ValueError("revocation_requires_verified_identity")
    if not isinstance(revocation_uid, str) or not revocation_uid.strip():
        raise ValueError("revocation_uid_required")
    if not callable(revocation_verifier):
        raise ValueError("trusted_revocation_verifier_required")
    result = _verification_result(revocation_verifier(
        uid=revocation_uid, subject_id=current["subject_id"],
        previous_attestation=current["attestation"],
    ), required=("transaction_hash", "block_number", "chain_id", "controller"))
    if not isinstance(result.get("controller"), str) or result["controller"].lower() != current["controller"]:
        raise ValueError("revocation_controller_mismatch")
    if not _SHA256.fullmatch(str(result["transaction_hash"]).removeprefix("0x").lower()):
        raise ValueError("revocation_transaction_hash_invalid")
    if isinstance(result["chain_id"], bool) or not isinstance(result["chain_id"], int) or result["chain_id"] <= 0:
        raise ValueError("revocation_chain_id_invalid")
    if result.get("revoked") is not True or result.get("confirmed") is not True:
        raise ValueError("revocation_not_confirmed")
    current["revocation"] = {"uid": revocation_uid, **dict(result)}
    current["status"] = "REVOKED"
    previous = current["history"][-1]["to"]
    current["history"].append({"from": previous, "to": "REVOKED",
                               "reason": "external_revocation_independently_verified"})
    current["record_sha256"] = _record_hash(current)
    return current


def set_unknown(record: Mapping[str, Any], *, reason: str) -> dict[str, Any]:
    """Mark a declared record as unresolved; never use UNKNOWN to erase a verified history."""
    current = _copy_valid_record(record)
    if current["status"] != "DECLARED":
        raise ValueError("unknown_transition_only_allowed_from_declared")
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("reason_required")
    current["status"] = "UNKNOWN"
    current["history"].append({"from": "DECLARED", "to": "UNKNOWN", "reason": reason.strip()})
    current["record_sha256"] = _record_hash(current)
    return current
