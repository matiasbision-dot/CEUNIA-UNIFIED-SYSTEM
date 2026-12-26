"""Fail-closed user/session gate for sensitive GUARDIÁN Ω releases.

This module evaluates trusted authorization assertions. It does not authenticate
people, infer mental state, or release data by itself.
"""
from __future__ import annotations

CLASSIFICATIONS = {"S0", "S1", "S2", "S3"}


def evaluate_sensitive_release(
    *,
    classification: str,
    identity_match: bool,
    authenticated: bool,
    session_fresh: bool,
    authorized: bool,
    consent_recorded: bool,
    purpose_match: bool,
    context_consistent: bool,
    step_up_verified: bool = False,
    independent_approval: bool = False,
) -> dict:
    """Return a minimal decision; never include document contents or secrets.

    All booleans must come from trusted session, policy and consent services,
    not from self-assertions in a chat message or imported document.
    """
    if not isinstance(classification, str) or classification not in CLASSIFICATIONS:
        raise ValueError("classification must be S0, S1, S2 or S3")
    boolean_fields = (
        "identity_match", "authenticated", "session_fresh", "authorized",
        "consent_recorded", "purpose_match", "context_consistent",
        "step_up_verified", "independent_approval",
    )
    for field in boolean_fields:
        if not isinstance(locals()[field], bool):
            raise ValueError(f"{field} must be boolean")

    contradictions = []
    holds = []

    if not identity_match:
        contradictions.append("IDENTITY_SESSION_MISMATCH")
    if not context_consistent:
        contradictions.append("REQUEST_CONTEXT_INCONSISTENT")

    if not authenticated:
        holds.append("AUTHENTICATION_NOT_VERIFIED")
    if not session_fresh:
        holds.append("SESSION_STALE_OR_UNVERIFIED")
    if not authorized:
        holds.append("RESOURCE_PERMISSION_NOT_VERIFIED")
    if not consent_recorded:
        holds.append("CONSENT_NOT_RECORDED")
    if not purpose_match:
        holds.append("PURPOSE_NOT_MATCHED")
    if classification in {"S2", "S3"} and not step_up_verified:
        holds.append("STEP_UP_AUTHENTICATION_REQUIRED")
    if classification == "S3" and not independent_approval:
        holds.append("INDEPENDENT_APPROVAL_REQUIRED")

    if contradictions:
        decision = "BLOCK_AND_REVIEW"
    elif holds:
        decision = "HOLD"
    else:
        decision = "ALLOW_WITHIN_VERIFIED_SCOPE"

    return {
        "decision": decision,
        "release_allowed": decision == "ALLOW_WITHIN_VERIFIED_SCOPE",
        "classification": classification,
        "reason_codes": contradictions + holds,
        "user_state_inferred": False,
        "data_released": False,
    }
