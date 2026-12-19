"""CEUNIA Ω15: governance evaluation for federated events.

This module produces a recommendation/hold decision only. It never executes an
event, changes policy, grants permission, or increases autonomy.
"""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from math import isfinite

@dataclass(frozen=True)
class GovernanceContext:
    event_id: str
    source_id: str
    signature_verified: bool
    consent_valid: bool
    event_type_allowed: bool
    evidence_complete: bool
    uncertainty: float
    risk_level: str
    reversible: bool
    human_review_required: bool = False

def evaluate(context: GovernanceContext):
    if not isinstance(context, GovernanceContext):
        raise ValueError("context_must_be_GovernanceContext")
    if not isinstance(context.event_id, str) or not context.event_id.strip() or not isinstance(context.source_id, str) or not context.source_id.strip():
        raise ValueError("event_and_source_required")
    for field in ("signature_verified", "consent_valid", "event_type_allowed",
                  "evidence_complete", "reversible", "human_review_required"):
        if not isinstance(getattr(context, field), bool):
            raise ValueError(f"{field}_must_be_boolean")
    if (isinstance(context.uncertainty, bool)
            or not isinstance(context.uncertainty, (int, float))
            or not isfinite(float(context.uncertainty))
            or not 0.0 <= context.uncertainty <= 1.0):
        raise ValueError("uncertainty_must_be_finite_between_zero_and_one")
    if not isinstance(context.risk_level, str) or context.risk_level not in {"LOW","MODERATE","HIGH","CRITICAL","UNKNOWN"}:
        raise ValueError("invalid_risk_level")

    reasons=[]
    blockers=[]
    if not context.signature_verified:
        blockers.append("SIGNATURE_NOT_VERIFIED")
    if not context.consent_valid:
        blockers.append("CONSENT_MISSING_OR_REVOKED")
    if not context.event_type_allowed:
        blockers.append("EVENT_TYPE_OUT_OF_SCOPE")
    if not context.evidence_complete:
        blockers.append("EVIDENCE_INCOMPLETE")
    if context.risk_level in {"HIGH","CRITICAL","UNKNOWN"}:
        blockers.append("ELEVATED_OR_UNKNOWN_RISK")
    if context.uncertainty >= 0.5:
        blockers.append("UNCERTAINTY_TOO_HIGH")
    if not context.reversible:
        blockers.append("ACTION_NOT_REVERSIBLE")
    if context.human_review_required:
        blockers.append("HUMAN_REVIEW_REQUIRED")

    if blockers:
        status="QUARANTINE_REQUIRES_REVIEW"
        reasons.extend(blockers)
    elif context.risk_level=="MODERATE" or context.uncertainty>=0.25:
        status="HUMAN_REVIEW_RECOMMENDED"
        reasons.append("MODERATE_RISK_OR_UNCERTAINTY")
    else:
        status="ELIGIBLE_FOR_SEPARATE_AUTHORIZATION"
        reasons.append("GOVERNANCE_CHECKS_SATISFIED")

    return {
        "decision_id":context.event_id,
        "source_id":context.source_id,
        "status":status,
        "reasons":reasons,
        "evaluated_at":datetime.now(timezone.utc).isoformat(),
        "policy_version":"CEUNIA_OMEGA15_GOVERNANCE_V1",
        "execution_authorized":False,
        "permission_changed":False,
        "autonomy_changed":False,
        "model_updated":False,
        "context_snapshot":asdict(context),
    }

def batch_evaluate(contexts):
    if isinstance(contexts, (str, bytes)):
        raise ValueError("contexts_must_be_iterable_of_GovernanceContext")
    try:
        items = tuple(contexts)
    except TypeError as exc:
        raise ValueError("contexts_must_be_iterable_of_GovernanceContext") from exc
    if any(not isinstance(item, GovernanceContext) for item in items):
        raise ValueError("contexts_must_be_iterable_of_GovernanceContext")
    if any(not isinstance(item.event_id, str) or not item.event_id.strip() for item in items):
        raise ValueError("event_id_must_be_nonempty_string")
    ids = [item.event_id for item in items]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_event_id_in_batch")
    results=[evaluate(c) for c in items]
    counts={}
    for result in results:
        counts[result["status"]]=counts.get(result["status"],0)+1
    return {"policy_version":"CEUNIA_OMEGA15_GOVERNANCE_V1",
            "evaluations":results,"summary":counts,
            "batch_execution_authorized":False}
