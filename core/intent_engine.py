"""CEUNIA Intent Engine v2: evidence-grounded, ambiguity-aware intent resolution.

This engine arbitrates structured intent hypotheses supplied by upstream
language models/parsers. It does not pretend a rule-based parser understands
all natural language, and it never turns inferred intent into authorization.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
import math
from typing import Iterable


class IntentStatus(str, Enum):
    RESOLVED = "resolved"
    CLARIFICATION_REQUIRED = "clarification_required"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    CONFLICT = "conflict"


@dataclass(frozen=True)
class IntentHypothesis:
    intent_id: str
    goal: str
    desired_outcome: str
    confidence: float
    evidence: tuple[str, ...]
    constraints: tuple[str, ...] = ()
    preferences: tuple[str, ...] = ()
    affected_parties: tuple[str, ...] = ()
    external_effect: bool = False
    irreversible: bool = False
    requires_authorization: bool = False

    def __post_init__(self):
        for key in ("intent_id", "goal", "desired_outcome"):
            if not isinstance(getattr(self, key), str) or not getattr(self, key).strip():
                raise ValueError(f"{key}_required")
        if isinstance(self.confidence, bool) or not isinstance(self.confidence, (int, float)) or not math.isfinite(self.confidence) or not 0 <= self.confidence <= 1:
            raise ValueError("confidence_must_be_between_zero_and_one")
        for key in ("evidence", "constraints", "preferences", "affected_parties"):
            value = getattr(self, key)
            if not isinstance(value, tuple) or any(not isinstance(v, str) or not v.strip() for v in value):
                raise ValueError(f"invalid_{key}")
        for key in ("external_effect", "irreversible", "requires_authorization"):
            if not isinstance(getattr(self, key), bool):
                raise ValueError(f"invalid_{key}")


@dataclass(frozen=True)
class IntentPolicy:
    minimum_confidence: float = 0.70
    minimum_margin: float = 0.15
    require_evidence: bool = True

    def __post_init__(self):
        for key in ("minimum_confidence", "minimum_margin"):
            value = getattr(self, key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 1:
                raise ValueError(f"invalid_{key}")
        if not isinstance(self.require_evidence, bool):
            raise ValueError("invalid_require_evidence")


@dataclass(frozen=True)
class IntentDecision:
    status: str
    selected_intent_id: str | None
    confidence: float | None
    clarification_question: str | None
    alternatives: tuple[str, ...]
    reasons: tuple[str, ...]
    authorization_required: bool
    created_at: str
    record_hash: str


def resolve_intention(
    hypotheses: Iterable[IntentHypothesis],
    *,
    policy: IntentPolicy | None = None,
    clarification_question: str = "¿Cuál de estas intenciones representa mejor lo que querés lograr?",
    now: datetime | None = None,
) -> IntentDecision:
    """Resolve only when evidence, confidence and separation meet policy.

    Similar competing hypotheses are treated as ambiguity, not as an invitation
    to guess. Authorization is reported separately and is never granted here.
    """
    policy = policy or IntentPolicy()
    rows = tuple(hypotheses)
    if any(not isinstance(x, IntentHypothesis) for x in rows):
        raise ValueError("all_hypotheses_must_be_valid")
    if len({x.intent_id for x in rows}) != len(rows):
        raise ValueError("duplicate_intent_id")
    if not isinstance(clarification_question, str) or not clarification_question.strip():
        raise ValueError("clarification_question_required")
    now = now or datetime.now(timezone.utc)
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("timezone_aware_timestamp_required")

    ranked = sorted(rows, key=lambda x: (-x.confidence, x.intent_id))
    status = IntentStatus.INSUFFICIENT_EVIDENCE
    selected = None
    confidence = None
    question = None
    reasons = []

    if not ranked:
        reasons.append("no_intent_hypotheses")
    else:
        best = ranked[0]
        second = ranked[1] if len(ranked) > 1 else None
        evidence_ok = bool(best.evidence) if policy.require_evidence else True
        margin = best.confidence - second.confidence if second else 1.0
        if not evidence_ok:
            reasons.append("explicit_evidence_required")
        elif best.confidence < policy.minimum_confidence:
            reasons.append("confidence_below_threshold")
        elif second and margin < policy.minimum_margin:
            status = IntentStatus.CLARIFICATION_REQUIRED
            question = clarification_question.strip()
            reasons.append("competing_intents_too_close")
        else:
            status = IntentStatus.RESOLVED
            selected = best.intent_id
            confidence = float(best.confidence)
            reasons.append("evidence_and_confidence_thresholds_met")

    auth_required = False
    if selected is not None:
        chosen = next(x for x in ranked if x.intent_id == selected)
        auth_required = chosen.external_effect or chosen.irreversible or chosen.requires_authorization
        if auth_required:
            reasons.append("intent_resolution_is_not_action_authorization")

    payload = {
        "status": status.value,
        "selected_intent_id": selected,
        "confidence": confidence,
        "clarification_question": question,
        "alternatives": tuple(x.intent_id for x in ranked),
        "reasons": tuple(reasons),
        "authorization_required": auth_required,
        "created_at": now.astimezone(timezone.utc).isoformat(),
    }
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return IntentDecision(**payload, record_hash=digest)
