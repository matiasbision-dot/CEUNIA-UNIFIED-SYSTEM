"""CEUNIA Ω36 desirable-properties traceability gate.

This module turns architecture properties into explicit requirements, evidence
references, verification status, and review decisions. It does not grant execution,
permissions, autonomy, or modify any model/policy.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class PropertyStatus(str, Enum):
    PROPOSED = "PROPOSED"
    IMPLEMENTED = "IMPLEMENTED"
    TESTED = "TESTED"
    VERIFIED = "VERIFIED"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    description: str
    source_ref: str
    observed: bool = True

    def __post_init__(self) -> None:
        for name in ("evidence_id", "description", "source_ref"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if not isinstance(self.observed, bool):
            raise ValueError("observed must be boolean")


@dataclass(frozen=True)
class PropertyRecord:
    property_id: str
    title: str
    requirement: str
    verification_method: str
    status: PropertyStatus
    evidence: tuple[Evidence, ...] = ()
    review_required: bool = True

    def __post_init__(self) -> None:
        for name in ("property_id", "title", "requirement", "verification_method"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if not isinstance(self.status, PropertyStatus):
            raise ValueError("status must be a PropertyStatus")
        if not isinstance(self.evidence, tuple) or any(
            not isinstance(item, Evidence) for item in self.evidence
        ):
            raise ValueError("evidence must be a tuple of Evidence records")
        evidence_ids = [item.evidence_id for item in self.evidence]
        if len(evidence_ids) != len(set(evidence_ids)):
            raise ValueError("evidence_id values must be unique within a property")
        if not isinstance(self.review_required, bool):
            raise ValueError("review_required must be boolean")
        if self.status == PropertyStatus.VERIFIED and not self.evidence:
            raise ValueError("VERIFIED status requires evidence references")
        if self.status == PropertyStatus.VERIFIED and any(not e.observed for e in self.evidence):
            raise ValueError("VERIFIED status cannot rely on simulated-only evidence")


@dataclass(frozen=True)
class PropertyAudit:
    total: int
    by_status: dict[str, int]
    missing_evidence: tuple[str, ...]
    simulated_only: tuple[str, ...]
    mixed_evidence: tuple[str, ...]
    review_required: tuple[str, ...]
    eligible_for_review: tuple[str, ...]
    execution_authorized: bool = False
    permissions_changed: bool = False
    autonomy_changed: bool = False
    model_updated: bool = False


def audit_properties(records: Iterable[PropertyRecord]) -> PropertyAudit:
    if isinstance(records, (str, bytes)):
        raise ValueError("records_must_be_iterable_of_PropertyRecord")
    try:
        items = tuple(records)
    except TypeError as exc:
        raise ValueError("records_must_be_iterable_of_PropertyRecord") from exc
    if any(not isinstance(record, PropertyRecord) for record in items):
        raise ValueError("records_must_be_iterable_of_PropertyRecord")
    ids = [r.property_id for r in items]
    if len(ids) != len(set(ids)):
        raise ValueError("property_id values must be unique")

    counts = {s.value: sum(r.status == s for r in items) for s in PropertyStatus}
    missing = tuple(r.property_id for r in items if not r.evidence)
    simulated = tuple(
        r.property_id for r in items if r.evidence and not any(e.observed for e in r.evidence)
    )
    mixed = tuple(
        r.property_id for r in items
        if any(e.observed for e in r.evidence) and any(not e.observed for e in r.evidence)
    )
    review = tuple(r.property_id for r in items if r.review_required)
    eligible = tuple(
        r.property_id for r in items
        if r.status in (PropertyStatus.TESTED, PropertyStatus.VERIFIED)
        and r.evidence and all(e.observed for e in r.evidence)
    )
    return PropertyAudit(
        total=len(items),
        by_status=counts,
        missing_evidence=missing,
        simulated_only=simulated,
        mixed_evidence=mixed,
        review_required=review,
        eligible_for_review=eligible,
    )


def default_ceunia_properties() -> tuple[PropertyRecord, ...]:
    """Initial property catalog; all entries remain proposed until evidence is added."""
    definitions = (
        ("DP-01", "Human agency and consent", "Consent is explicit, scoped, revocable for future use, and checked before participation or action.", "Consent-state tests and withdrawal-flow review."),
        ("DP-02", "Privacy and data minimization", "Collect only task-relevant data; apply access, retention, and redaction rules.", "Schema inspection, privacy tests, and retention audit."),
        ("DP-03", "Provenance and integrity", "Each claim and event preserves source, timestamp, provenance class, and integrity metadata.", "Tamper tests and provenance completeness checks."),
        ("DP-04", "Observed vs simulated separation", "Synthetic, counterfactual, inferred, and observed evidence remain distinguishable.", "Mixed-source test cases and export audit."),
        ("DP-05", "Uncertainty and abstention", "Uncertainty can trigger wait, consult, request authorization, or abstain rather than act.", "Decision-boundary tests and false-activation audit."),
        ("DP-06", "Punto Albedrío", "Material policy, permission, or action changes require deliberation and separate authorization.", "Gate tests, authorization-negative tests, and decision trace review."),
        ("DP-07", "Reversibility and bounded autonomy", "Autonomy is scoped by domain, risk, and reversible controls; no automatic escalation.", "Permission-boundary tests and rollback review."),
        ("DP-08", "Interoperability", "Modules exchange versioned, validated contracts without assuming shared trust.", "Schema compatibility and contract tests."),
        ("DP-09", "Persistent memory governance", "Memory supports inspectability, correction, export, and appropriate deletion/redaction.", "Persistence, export, redaction, and recovery tests."),
        ("DP-10", "Human accountability", "High-impact decisions identify a responsible reviewer and preserve a reviewable rationale.", "Review-required path tests and audit sampling."),
        ("DP-11", "Adaptive evolution", "Changes are compared to a baseline, checked for regressions, versioned, and reversible.", "Paired evaluation, regression suite, rollback test."),
        ("DP-12", "Relational consent", "Collective signals require participant consent; avoid inferring social worth, intimacy, or identity.", "Consent mismatch, withdrawal, and privacy tests."),
        ("DP-13", "Security", "Trust boundaries, key handling, authorization, and hostile inputs are explicitly tested.", "Threat-model review and security test suite."),
        ("DP-14", "Observability", "Decisions and outcomes are traceable without exposing unnecessary personal data.", "Trace completeness and data minimization audit."),
    )
    return tuple(
        PropertyRecord(pid, title, requirement, method, PropertyStatus.PROPOSED)
        for pid, title, requirement, method in definitions
    )
