"""CEUNIA Ω10: auditable meta-evaluation of decisions. No self-modification."""
from dataclasses import dataclass, asdict
from typing import Optional
from math import isfinite

ACTIONS={"OBSERVE","WAIT","CONFIRM","ABSTAIN","ESCALATE","ACT"}
OUTCOMES={"SUPPORTED","UNSUPPORTED","INCONCLUSIVE","NOT_APPLICABLE"}

@dataclass(frozen=True)
class DecisionRecord:
    decision_id: str
    action: str
    objective: str
    evidence_ids: tuple[str,...]
    uncertainty: Optional[float]
    alternatives_considered: tuple[str,...]
    rationale: str
    human_review_required: bool=True

    def validate(self):
        for name, value in (("decision_id", self.decision_id), ("objective", self.objective),
                            ("rationale", self.rationale)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_required")
        if not isinstance(self.action, str) or self.action not in ACTIONS:
            raise ValueError("invalid_action")
        if (not isinstance(self.evidence_ids, tuple)
                or any(not isinstance(x, str) or not x.strip() for x in self.evidence_ids)):
            raise ValueError("evidence_ids_must_be_tuple_of_nonempty_strings")
        if len(set(self.evidence_ids)) != len(self.evidence_ids):
            raise ValueError("duplicate_evidence_ids")
        if (not isinstance(self.alternatives_considered, tuple)
                or any(not isinstance(x, str) or not x.strip() for x in self.alternatives_considered)):
            raise ValueError("alternatives_must_be_tuple_of_nonempty_strings")
        if len(set(self.alternatives_considered)) != len(self.alternatives_considered):
            raise ValueError("duplicate_alternatives")
        if self.uncertainty is not None and (
            isinstance(self.uncertainty, bool) or not isinstance(self.uncertainty, (int, float))
            or not isfinite(float(self.uncertainty)) or not 0 <= self.uncertainty <= 1
        ):
            raise ValueError("uncertainty_must_be_finite_between_0_and_1")
        if not isinstance(self.human_review_required, bool) or not self.human_review_required:
            raise ValueError("human_review_gate_cannot_be_disabled")
        return True

@dataclass(frozen=True)
class OutcomeReview:
    decision_id: str
    outcome: str
    reviewer: str
    evidence_ids: tuple[str,...]
    notes: str

    def validate(self):
        if not isinstance(self.outcome, str) or self.outcome not in OUTCOMES:
            raise ValueError("invalid_outcome")
        for name, value in (("decision_id", self.decision_id), ("reviewer", self.reviewer), ("notes", self.notes)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_required")
        if (not isinstance(self.evidence_ids, tuple)
                or any(not isinstance(x, str) or not x.strip() for x in self.evidence_ids)):
            raise ValueError("review_evidence_ids_must_be_tuple_of_nonempty_strings")
        if len(set(self.evidence_ids)) != len(self.evidence_ids):
            raise ValueError("duplicate_review_evidence_ids")
        return True

def meta_evaluate(decision: DecisionRecord, review: OutcomeReview):
    if not isinstance(decision, DecisionRecord) or not isinstance(review, OutcomeReview):
        raise ValueError("decision_and_review_types_required")
    decision.validate(); review.validate()
    if decision.decision_id != review.decision_id: raise ValueError("decision_id_mismatch")
    # The evaluator records the adjudication; it does not infer correctness from the action label.
    return {
      "decision":asdict(decision),
      "outcome_review":asdict(review),
      "assessment":{
        "status":"HUMAN_ADJUDICATED" if review.outcome!="INCONCLUSIVE" else "INCONCLUSIVE",
        "outcome":review.outcome,
        "decision_quality_score":None,
        "causal_attribution":"NOT_ESTABLISHED",
        "learning_candidate":review.outcome in {"SUPPORTED","UNSUPPORTED"},
        "requires_independent_review":True
      },
      "guardrails":{
        "model_updated":False,"policy_changed":False,"permissions_changed":False,
        "autonomy_changed":False,"external_action_taken":False
      },
      "limitations":[
        "A reviewed outcome does not by itself establish that the decision caused it",
        "Outcome labels depend on reviewer judgment and evidence quality",
        "No scalar decision-quality score is inferred",
        "Learning candidates require independent review before any future use"
      ]
    }
