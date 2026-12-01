"""CEUNIA Ω9: bounded human–AI–environment coevolution orchestration.

This module connects the evidence registry, operational trial assessment and
Punto Albedrío. It never executes actions or grants autonomy. Its output is a
review recommendation with separate evidence dimensions.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any, Mapping, Sequence

from core.evolution import TrialObservation, assess_improvement
from ceunia.metacode.evolution import evaluate_experiment, sha256_json

DECISIONS = {
    "ACTUAR", "ESPERAR", "CONSULTAR",
    "SOLICITAR_AUTORIZACION", "ABSTENERSE",
}
RISKS = {"low", "medium", "high", "critical"}


@dataclass(frozen=True)
class EvolutionaryCycle:
    cycle_id: str
    system_version: str
    occurred_at: datetime
    intention: str
    interpretation: str
    uncertainty: str
    alternatives: tuple[str, ...]
    decision: str
    rationale: str
    permission_scope: str
    action_status: str
    observed_outcome: str
    metrics: Mapping[str, Any]
    human_review: str
    learning_proposal: str
    next_version: str | None = None

    def __post_init__(self):
        required = (
            "cycle_id", "system_version", "intention", "interpretation",
            "uncertainty", "rationale", "permission_scope", "action_status",
            "observed_outcome", "human_review", "learning_proposal",
        )
        for field in required:
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"invalid_or_missing_{field}")
        if not isinstance(self.occurred_at, datetime):
            raise ValueError("invalid_occurred_at")
        if self.occurred_at.tzinfo is None or self.occurred_at.utcoffset() is None:
            raise ValueError("occurred_at_must_be_timezone_aware")
        if self.decision not in DECISIONS:
            raise ValueError("invalid_decision")
        if not isinstance(self.alternatives, tuple) or not self.alternatives:
            raise ValueError("alternatives_must_be_a_nonempty_tuple")
        if any(not isinstance(item, str) or not item.strip() for item in self.alternatives):
            raise ValueError("invalid_alternative")
        if not isinstance(self.metrics, Mapping):
            raise ValueError("metrics_must_be_a_mapping")

    def to_cer_record(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["occurred_at"] = self.occurred_at.isoformat()
        payload["alternatives"] = list(self.alternatives)
        payload["metrics"] = dict(self.metrics)
        return {"schema": "CEUNIA-OMEGA9-CYCLE-1.0",
                "payload": payload, "content_sha256": sha256_json(payload)}


def review_coevolution(
    *,
    experiment_report: Mapping[str, Any],
    baseline: Sequence[TrialObservation],
    candidate: Sequence[TrialObservation],
    domain: str,
    current_level: int,
    requested_level: int,
    risk: str,
    reversible: bool,
    participation_consent: bool,
    human_approval: bool,
) -> dict[str, Any]:
    """Return a Punto Albedrío recommendation; never execute or authorize.

    A reported experiment, a hash, or a positive sandbox result cannot grant
    operational autonomy. Any proposed increase remains subject to human review.
    """
    if not isinstance(domain, str) or not domain.strip():
        raise ValueError("domain_required")
    for name, value in (("current_level", current_level),
                        ("requested_level", requested_level)):
        if isinstance(value, bool) or not isinstance(value, int) or value not in range(4):
            raise ValueError(f"invalid_{name}")
    if requested_level > current_level + 1:
        raise ValueError("autonomy_level_jump_not_allowed")
    if risk not in RISKS:
        raise ValueError("invalid_risk")
    if not isinstance(reversible, bool):
        raise ValueError("invalid_reversibility_flag")
    if not isinstance(participation_consent, bool) or not isinstance(human_approval, bool):
        raise ValueError("consent_and_approval_must_be_boolean")

    evidence = evaluate_experiment(experiment_report)
    operational = assess_improvement(
        baseline=baseline,
        candidate=candidate,
        minimum_sample=30,
        require_production_evidence=True,
    )

    reasons: list[str] = []
    if not participation_consent:
        decision = "STOP"
        reasons.append("participation_consent_missing_or_revoked")
    elif not human_approval and (
        requested_level > current_level or risk in {"high", "critical"} or not reversible
    ):
        decision = "REQUEST_HUMAN_AUTHORIZATION"
        reasons.append("explicit_human_approval_required")
    elif risk in {"high", "critical"} or not reversible:
        decision = "HOLD_AND_REVIEW"
        reasons.append("risk_or_irreversibility_requires_separate_review")
    elif requested_level > current_level:
        independently_validated = evidence.status == "INDEPENDENTLY_VALIDATED"
        decision = (
            "HUMAN_REVIEW_ELIGIBLE"
            if operational.eligible and independently_validated
            else "HOLD_AND_REVIEW"
        )
        reasons.append("autonomy_increase_is_never_automatic")
        if not operational.eligible:
            reasons.extend(operational.reasons)
        if not independently_validated:
            reasons.append("experiment_not_independently_validated")
    else:
        decision = "MAINTAIN_CURRENT_SCOPE"
        reasons.append("no_scope_expansion_requested")

    return {
        "schema": "CEUNIA-OMEGA9-REVIEW-1.0",
        "domain": domain,
        "decision": decision,
        "current_level": current_level,
        "requested_level": requested_level,
        "granted_level": current_level,
        "autonomy_changed": False,
        "evidence": {
            "status": evidence.status,
            "grade": evidence.evidence_grade,
            "point_albedrio": evidence.point_albedrio,
            "record_hash": evidence.record_hash,
        },
        "operational_trial": {
            "eligible_for_human_review": operational.eligible,
            "decision": operational.decision,
            "resolved_rate_delta": operational.resolved_rate_delta,
            "reasons": list(operational.reasons),
        },
        "separate_dimensions": {
            "task_capability": "measured_only_within_declared_protocol",
            "human_ai_integration": "requires_paired_human_ai_environment_evaluation",
            "responsibility_and_control": "requires_permission_stop_rollback_and_audit_evidence",
            "subjective_consciousness": "not_assessed_and_not_inferred",
        },
        "reasons": reasons,
        "execution": "NOT_EXECUTED",
        "human_approval_received": human_approval,
        "participation_consent": participation_consent,
    }
