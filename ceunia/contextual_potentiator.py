"""Context-aware, evidence-gated recommendations for CEUNIA Potenciador.

The selector recommends a configuration; it never executes or authorizes it.
Losses must be measured on comparable out-of-sample observations in the same
context. This is a deterministic policy layer, not a learned or validated model.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
import math
from typing import Iterable

class Recommendation(str, Enum):
    KEEP_BASELINE = "keep_baseline"
    POTENTIATE = "potentiate"
    WAIT_FOR_EVIDENCE = "wait_for_evidence"

@dataclass(frozen=True)
class CandidateEvidence:
    name: str
    context: str
    sample_count: int
    baseline_loss: float
    candidate_loss: float
    incremental_cost: float = 0.0
    risk: float = 0.0
    inertia: float = 0.0
    evidence_refs: tuple[str, ...] = ()
    def __post_init__(self):
        if not isinstance(self.name,str) or not self.name.strip() or not isinstance(self.context,str) or not self.context.strip(): raise ValueError("candidate_name_and_context_required")
        if isinstance(self.sample_count,bool) or not isinstance(self.sample_count,int) or self.sample_count<0: raise ValueError("sample_count_must_be_nonnegative_integer")
        for field in ("baseline_loss","candidate_loss","incremental_cost","risk","inertia"):
            value=getattr(self,field)
            if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)): raise ValueError(field+"_must_be_finite")
        if min(self.baseline_loss,self.candidate_loss,self.incremental_cost)<0: raise ValueError("loss_and_cost_must_be_nonnegative")
        for field in ("risk","inertia"):
            if not 0<=getattr(self,field)<=1: raise ValueError(field+"_must_be_between_0_and_1")
        if any(not isinstance(ref,str) or not ref.strip() for ref in self.evidence_refs): raise ValueError("evidence_refs_must_be_nonempty_strings")
    @property
    def relative_gain(self):
        return (self.baseline_loss-self.candidate_loss)/self.baseline_loss if self.baseline_loss>0 else None

@dataclass(frozen=True)
class SelectorPolicy:
    min_samples: int = 100
    min_relative_gain: float = 0.01
    max_incremental_cost: float = 0.25
    max_risk: float = 0.25
    max_inertia: float = 0.75
    def __post_init__(self):
        if isinstance(self.min_samples,bool) or not isinstance(self.min_samples,int) or self.min_samples<1: raise ValueError("min_samples_must_be_positive_integer")
        if not math.isfinite(float(self.min_relative_gain)) or not 0<=self.min_relative_gain<=1: raise ValueError("min_relative_gain_must_be_between_0_and_1")
        for field in ("max_incremental_cost","max_risk","max_inertia"):
            value=getattr(self,field)
            if not math.isfinite(float(value)) or value<0 or (field!="max_incremental_cost" and value>1): raise ValueError(field+"_outside_allowed_range")

@dataclass(frozen=True)
class Selection:
    recommendation: Recommendation
    candidate_name: str
    context: str
    relative_gain: float|None
    reasons: tuple[str,...]
    evidence_refs: tuple[str,...]
    authorization_status: str = "not_granted"
    execution_status: str = "not_executed"

def select_configuration(candidates: Iterable[CandidateEvidence], *, context: str, policy: SelectorPolicy=SelectorPolicy()) -> Selection:
    """Recommend only candidates clearing all guardrails in the named context."""
    if not isinstance(context,str) or not context.strip(): raise ValueError("context_required")
    items=tuple(candidates)
    if any(not isinstance(item,CandidateEvidence) for item in items): raise ValueError("candidates_must_be_candidate_evidence")
    matching=[item for item in items if item.context==context]
    if not matching: return Selection(Recommendation.WAIT_FOR_EVIDENCE,"baseline",context,None,("no_candidate_evidence_for_context",),())
    eligible=[]
    for item in matching:
        gain=item.relative_gain
        if gain is None or item.sample_count<policy.min_samples or gain<policy.min_relative_gain: continue
        if item.incremental_cost>policy.max_incremental_cost or item.risk>policy.max_risk or item.inertia>policy.max_inertia: continue
        eligible.append((gain,item))
    if not eligible:
        return Selection(Recommendation.KEEP_BASELINE,"baseline",context,0.0,("no_candidate_cleared_all_guardrails",),tuple(ref for item in matching for ref in item.evidence_refs))
    gain,winner=max(eligible,key=lambda pair:(pair[0],-pair[1].incremental_cost,pair[1].name))
    return Selection(Recommendation.POTENTIATE,winner.name,context,gain,("same_context_oos_gain_above_threshold","sample_floor_met","cost_risk_and_inertia_within_limits"),winner.evidence_refs)
