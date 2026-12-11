"""Punto Albedrío and evolutionary autonomy for ONECLICK mobility.

The policy may advance preparation, ask for missing evidence, wait, reject
inconsistent input, or escalate. It never authorizes a booking or payment.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import hashlib
import json

from .mobility import MobilityAssessment


class PAAction(str, Enum):
    REQUEST_MISSING_DATA = "REQUEST_MISSING_DATA"
    REQUEST_ROUTE_CONFIRMATION = "REQUEST_ROUTE_CONFIRMATION"
    WAIT_FOR_PROVIDER_QUOTE = "WAIT_FOR_PROVIDER_QUOTE"
    REJECT_INCONSISTENT_EVIDENCE = "REJECT_INCONSISTENT_EVIDENCE"
    CONTINUE_TO_USER_REVIEW = "CONTINUE_TO_USER_REVIEW"
    ESCALATE_TO_HUMAN = "ESCALATE_TO_HUMAN"
    PRESERVE_STATE = "PRESERVE_STATE"


@dataclass(frozen=True)
class PAContext:
    assessment: MobilityAssessment
    evidence_ids: tuple[str, ...]
    user_requested_action: str
    now: datetime
    risk_flags: tuple[str, ...] = ()
    prior_failure_count: int = 0


@dataclass(frozen=True)
class PADecision:
    decision_id: str
    action: PAAction
    rationale: str
    evidence_ids: tuple[str, ...]
    decided_at: datetime
    execution_authorized: bool = False
    booking_authorized: bool = False
    payment_authorized: bool = False


def evaluate_punto_albedrio(context: PAContext) -> PADecision:
    """Choose the safest next preparation step from explicit evidence.

    This is bounded operational autonomy, not subjective consciousness.
    Re-evaluating the same context yields the same decision ID.
    """
    if not isinstance(context, PAContext):
        raise ValueError("pa_context_required")
    if context.now.tzinfo is None or context.now.utcoffset() is None:
        raise ValueError("pa_timestamp_must_be_timezone_aware")
    if not isinstance(context.assessment, MobilityAssessment):
        raise ValueError("mobility_assessment_required")
    if not isinstance(context.evidence_ids, tuple) or any(
        not isinstance(item, str) or not item.strip() for item in context.evidence_ids
    ):
        raise ValueError("evidence_ids_must_be_nonblank_tuple")
    if not isinstance(context.user_requested_action, str) or not context.user_requested_action.strip():
        raise ValueError("user_requested_action_required")
    if isinstance(context.prior_failure_count, bool) or not isinstance(context.prior_failure_count, int) or context.prior_failure_count < 0:
        raise ValueError("prior_failure_count_must_be_non_negative_integer")
    if any(not isinstance(flag, str) or not flag.strip() for flag in context.risk_flags):
        raise ValueError("risk_flags_must_be_nonblank")

    assessment = context.assessment
    if context.prior_failure_count >= 3 or context.risk_flags:
        action, rationale = PAAction.ESCALATE_TO_HUMAN, "risk_flag_or_repeated_failure_requires_human_review"
    elif assessment.status == "NEEDS_DETAILS":
        action, rationale = PAAction.REQUEST_MISSING_DATA, "required_route_or_provider_data_missing"
    elif assessment.status == "ROUTE_CONFIRMATION_REQUIRED":
        action, rationale = PAAction.REQUEST_ROUTE_CONFIRMATION, "route_must_be_confirmed_by_user"
    elif assessment.status == "LIVE_QUOTE_REQUIRED":
        action, rationale = PAAction.WAIT_FOR_PROVIDER_QUOTE, "provider_quote_not_available"
    elif assessment.status == "STALE_QUOTE":
        action, rationale = PAAction.WAIT_FOR_PROVIDER_QUOTE, "quote_is_stale_or_expired_refresh_required"
    elif assessment.status == "INVALID_QUOTE":
        action, rationale = PAAction.REJECT_INCONSISTENT_EVIDENCE, "quote_evidence_failed_validation"
    elif assessment.status == "READY_FOR_REVIEW" and assessment.ready_for_review:
        action, rationale = PAAction.CONTINUE_TO_USER_REVIEW, "validated_quote_may_be_presented_for_explicit_user_decision"
    else:
        action, rationale = PAAction.PRESERVE_STATE, "unrecognized_state_preserved_fail_closed"

    payload = {
        "action": action.value,
        "rationale": rationale,
        "evidence_ids": list(context.evidence_ids),
        "user_requested_action": context.user_requested_action.strip(),
        "decided_at": context.now.isoformat(),
        "assessment_status": assessment.status,
        "risk_flags": list(context.risk_flags),
        "prior_failure_count": context.prior_failure_count,
    }
    decision_id = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return PADecision(
        decision_id=decision_id,
        action=action,
        rationale=rationale,
        evidence_ids=context.evidence_ids,
        decided_at=context.now,
    )
