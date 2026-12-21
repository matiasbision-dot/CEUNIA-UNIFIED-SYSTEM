"""CEUNIA meta-evolution governance primitives.

Consultative and evidence-gated: this module records, evaluates and recommends.
It does not grant autonomy, execute actions, or claim subjective consciousness.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from typing import Any, Iterable


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


@dataclass(frozen=True)
class AuditFinding:
    check: str
    status: str
    detail: str
    evidence_ref: str | None = None


def meta_audit(*, artifacts: Iterable[dict], ci_checks: Iterable[dict],
               required_fields: Iterable[str] = ("evidence_ref", "sha256")) -> list[AuditFinding]:
    """Audit traceability and CI declarations; never infer success from missing data."""
    findings: list[AuditFinding] = []
    artifacts = list(artifacts)
    ci_checks = list(ci_checks)
    if not artifacts:
        findings.append(AuditFinding("artifact_inventory", "ABSTAIN", "No artifacts supplied"))
    for i, item in enumerate(artifacts):
        missing = [field for field in required_fields if not item.get(field)]
        findings.append(AuditFinding(
            f"artifact_{i}_traceability",
            "FAIL" if missing else "PASS",
            "Missing: " + ", ".join(missing) if missing else "Evidence reference and digest present",
            item.get("evidence_ref"),
        ))
    if not ci_checks:
        findings.append(AuditFinding("ci", "ABSTAIN", "No CI checks supplied"))
    for check in ci_checks:
        conclusion = check.get("conclusion")
        status = "PASS" if check.get("status") == "completed" and conclusion == "success" else (
            "FAIL" if conclusion in {"failure", "cancelled", "timed_out"} else "ABSTAIN")
        findings.append(AuditFinding(
            f"ci:{check.get('name', 'unnamed')}", status,
            f"status={check.get('status')}; conclusion={conclusion}",
            check.get("url"),
        ))
    return findings


class LivingMemoryLedger:
    """Append-only, hash-chained event ledger; caller persists returned records."""
    def __init__(self, prior_records: Iterable[dict] = ()):
        self.records = list(prior_records)
        self.previous_hash = self.records[-1]["record_hash"] if self.records else "GENESIS"

    def append(self, *, event_type: str, content: dict, evidence_refs: Iterable[str],
               attribution: str, observed_at: str | None = None) -> dict:
        if not event_type.strip() or not attribution.strip():
            raise ValueError("event_type_and_attribution_required")
        refs = list(evidence_refs)
        if not refs:
            raise ValueError("at_least_one_evidence_ref_required")
        timestamp = observed_at or datetime.now(timezone.utc).isoformat()
        payload = {
            "sequence": len(self.records) + 1, "event_type": event_type,
            "content": content, "evidence_refs": refs, "attribution": attribution,
            "observed_at": timestamp, "previous_hash": self.previous_hash,
        }
        record = dict(payload, record_hash=sha256(_canonical(payload).encode()).hexdigest())
        self.records.append(record)
        self.previous_hash = record["record_hash"]
        return record

    def verify(self) -> bool:
        previous = "GENESIS"
        for expected_sequence, record in enumerate(self.records, 1):
            payload = {k: v for k, v in record.items() if k != "record_hash"}
            if record.get("sequence") != expected_sequence or record.get("previous_hash") != previous:
                return False
            if sha256(_canonical(payload).encode()).hexdigest() != record.get("record_hash"):
                return False
            previous = record["record_hash"]
        return True


@dataclass(frozen=True)
class PARecommendation:
    status: str
    reason: str
    alternatives: tuple[str, ...]
    evidence_refs: tuple[str, ...]
    authorization_status: str = "NOT_GRANTED"
    execution_status: str = "NOT_EXECUTED"


def recommend_point_of_albedo(*, trigger: str, alternatives: Iterable[str],
                              evidence_refs: Iterable[str], uncertainty: str) -> PARecommendation:
    """Create a deliberate review point; never authorizes or performs an action."""
    options, refs = tuple(alternatives), tuple(evidence_refs)
    if not trigger.strip():
        raise ValueError("pa_trigger_required")
    if not refs:
        return PARecommendation("WAIT_FOR_EVIDENCE", "No evidence references", options, ())
    if len(options) < 2:
        return PARecommendation("CONTINUE_OR_GATHER_OPTIONS",
                                "Fewer than two explicit pathways", options, refs)
    return PARecommendation("METAOBSERVE", uncertainty or "Review alternatives before continuing",
                            options, refs)


@dataclass(frozen=True)
class Discovery:
    discovery_id: str
    description: str
    evidence_refs: tuple[str, ...]
    status: str
    validation_result: str | None = None
    institutional_value: str | None = None


def register_serendipity(*, discovery_id: str, description: str,
                         evidence_refs: Iterable[str]) -> Discovery:
    refs = tuple(evidence_refs)
    if not discovery_id.strip() or not description.strip():
        raise ValueError("discovery_identity_and_description_required")
    if not refs:
        return Discovery(discovery_id, description, (), "UNVERIFIED")
    return Discovery(discovery_id, description, refs, "PENDING_VALIDATION")


def validate_serendipity(discovery: Discovery, *, validation_evidence: Iterable[str],
                         result: str, institutional_value: str | None = None) -> Discovery:
    refs = tuple(validation_evidence)
    if not refs:
        return Discovery(discovery.discovery_id, discovery.description,
                         discovery.evidence_refs, "UNVERIFIED",
                         "Validation evidence absent", None)
    status = "VALIDATED" if result == "SUPPORTED" else "NOT_SUPPORTED"
    return Discovery(discovery.discovery_id, discovery.description,
                     discovery.evidence_refs + refs, status, result,
                     institutional_value if status == "VALIDATED" else None)


def compare_interia_proposals(proposals: Iterable[dict]) -> dict:
    """Compare agent proposals by evidence and attribution; no automatic execution."""
    rows = list(proposals)
    if not rows:
        return {"status": "ABSTAIN", "reason": "No proposals", "selected": None}
    eligible = [p for p in rows if p.get("evidence_refs") and p.get("agent_id")
                and p.get("attribution") and p.get("result")]
    if not eligible:
        return {"status": "ABSTAIN", "reason": "No proposal meets evidence/attribution contract",
                "selected": None}
    eligible.sort(key=lambda p: (p.get("independent_replications", 0),
                                 p.get("evidence_quality", 0)), reverse=True)
    top = eligible[0]
    return {
        "status": "RECOMMEND_REVIEW", "selected": top,
        "compared": len(rows), "eligible": len(eligible),
        "authorization_status": "NOT_GRANTED", "execution_status": "NOT_EXECUTED",
    }
