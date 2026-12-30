"""CEUNIA self-observation: evidence-aware audit of its own progress claims.

This first executable PCIAE slice checks claim classification and provenance
structure. It does not establish truth, external validation, or authority.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import hashlib
import json
from typing import Iterable


class ClaimType(str, Enum):
    INTENTION = "INTENTION"
    ACTION = "ACTION"
    RESULT = "RESULT"
    EVIDENCE = "EVIDENCE"


class VerificationStatus(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    INTERNALLY_VERIFIED = "INTERNALLY_VERIFIED"
    REPRODUCED = "REPRODUCED"
    EXTERNALLY_VALIDATED = "EXTERNALLY_VALIDATED"


@dataclass(frozen=True)
class ProgressEvidence:
    evidence_id: str
    evidence_type: str
    reference: str
    provenance: str
    description: str

    def __post_init__(self):
        for name in ("evidence_id", "evidence_type", "reference", "provenance", "description"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_required")


@dataclass(frozen=True)
class ProgressClaim:
    claim_id: str
    cycle_id: str
    claim_type: ClaimType
    statement: str
    actor: str
    timestamp: str
    system_version: str
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    action_reference: str | None = None
    evidence: tuple[ProgressEvidence, ...] = ()
    observed_result: str | None = None
    limitations: tuple[str, ...] = ()

    def __post_init__(self):
        for name in ("claim_id", "cycle_id", "statement", "actor", "timestamp", "system_version"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_required")
        if not isinstance(self.claim_type, ClaimType):
            raise ValueError("invalid_claim_type")
        if not isinstance(self.verification_status, VerificationStatus):
            raise ValueError("invalid_verification_status")
        if not isinstance(self.evidence, tuple) or any(not isinstance(x, ProgressEvidence) for x in self.evidence):
            raise ValueError("evidence_must_be_tuple_of_ProgressEvidence")
        if not isinstance(self.limitations, tuple) or any(not isinstance(x, str) or not x.strip() for x in self.limitations):
            raise ValueError("limitations_must_be_nonempty_strings")


@dataclass(frozen=True)
class ClaimAudit:
    claim_id: str
    declared_type: str
    verification_status: str
    structural_status: str
    findings: tuple[str, ...]
    evidence_count: int
    audit_hash: str


def audit_progress_claim(claim: ProgressClaim) -> ClaimAudit:
    """Audit one CEUNIA progress claim without upgrading its declared status."""
    if not isinstance(claim, ProgressClaim):
        raise ValueError("claim_must_be_ProgressClaim")
    findings: list[str] = []
    if claim.claim_type is ClaimType.INTENTION:
        if claim.action_reference or claim.observed_result:
            findings.append("intention_contains_action_or_result_fields")
    elif claim.claim_type is ClaimType.ACTION:
        if not claim.action_reference:
            findings.append("action_reference_missing")
        if not claim.evidence:
            findings.append("action_evidence_missing")
        if claim.observed_result:
            findings.append("action_claim_contains_unclassified_result")
    elif claim.claim_type is ClaimType.RESULT:
        if not claim.action_reference:
            findings.append("result_action_reference_missing")
        if not claim.observed_result:
            findings.append("observed_result_missing")
        if not claim.evidence:
            findings.append("result_evidence_missing")
    elif claim.claim_type is ClaimType.EVIDENCE:
        if not claim.evidence:
            findings.append("evidence_record_missing")
    if claim.verification_status is not VerificationStatus.UNVERIFIED and not claim.evidence:
        findings.append("verification_status_exceeds_available_evidence")
    status = "STRUCTURAL_GAP" if findings else "STRUCTURALLY_CONSISTENT"
    payload = {
        "claim": asdict(claim),
        "structural_status": status,
        "findings": findings,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=lambda x: x.value)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return ClaimAudit(
        claim_id=claim.claim_id,
        declared_type=claim.claim_type.value,
        verification_status=claim.verification_status.value,
        structural_status=status,
        findings=tuple(findings),
        evidence_count=len(claim.evidence),
        audit_hash=digest,
    )


def audit_progress_claims(claims: Iterable[ProgressClaim]) -> tuple[ClaimAudit, ...]:
    if isinstance(claims, (str, bytes)):
        raise ValueError("claims_must_be_iterable")
    try:
        items = tuple(claims)
    except TypeError as exc:
        raise ValueError("claims_must_be_iterable") from exc
    if len({item.claim_id for item in items if isinstance(item, ProgressClaim)}) != len(items):
        raise ValueError("claim_ids_must_be_unique_and_valid")
    return tuple(audit_progress_claim(item) for item in items)
