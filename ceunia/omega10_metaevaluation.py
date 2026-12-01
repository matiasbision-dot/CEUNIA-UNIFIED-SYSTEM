"""CEUNIA Ω10: auditable meta-evaluation of decisions. No self-modification."""
from dataclasses import dataclass, asdict
from typing import Optional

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
        if not self.decision_id.strip(): raise ValueError("decision_id_required")
        if self.action not in ACTIONS: raise ValueError("invalid_action")
        if not self.objective.strip() or not self.rationale.strip(): raise ValueError("objective_and_rationale_required")
        if len(set(self.evidence_ids))!=len(self.evidence_ids): raise ValueError("duplicate_evidence_ids")
        if any(not x.strip() for x in self.evidence_ids): raise ValueError("empty_evidence_id")
        if self.uncertainty is not None and (isinstance(self.uncertainty,bool) or not 0<=self.uncertainty<=1):
            raise ValueError("uncertainty_must_be_between_0_and_1")
        if not self.human_review_required: raise ValueError("human_review_gate_cannot_be_disabled")
        return True

@dataclass(frozen=True)
class OutcomeReview:
    decision_id: str
    outcome: str
    reviewer: str
    evidence_ids: tuple[str,...]
    notes: str

    def validate(self):
        if self.outcome not in OUTCOMES: raise ValueError("invalid_outcome")
        if not self.decision_id.strip() or not self.reviewer.strip(): raise ValueError("decision_id_and_reviewer_required")
        if len(set(self.evidence_ids))!=len(self.evidence_ids): raise ValueError("duplicate_review_evidence_ids")
        if not self.notes.strip(): raise ValueError("review_notes_required")
        return True

def meta_evaluate(decision: DecisionRecord, review: OutcomeReview):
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
