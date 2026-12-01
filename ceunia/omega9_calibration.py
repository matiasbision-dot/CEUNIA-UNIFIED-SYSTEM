"""CEUNIA Ω9 evidence calibration framework. Synthetic-only; no policy auto-selection."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class Candidate:
    name: str
    false_confirmation_rate: float
    detection_delay: float
    wait_cost: float
    confirmation_rate: float

    def __post_init__(self):
        for key in ("false_confirmation_rate","detection_delay","wait_cost","confirmation_rate"):
            value=getattr(self,key)
            if isinstance(value,bool) or not isinstance(value,(int,float)) or not 0 <= value:
                raise ValueError(f"{key}_must_be_nonnegative")
        if self.false_confirmation_rate>1 or self.confirmation_rate>1:
            raise ValueError("rates_must_be_in_[0,1]")

def pareto_front(candidates: Iterable[Candidate]) -> list[Candidate]:
    """Return non-dominated options; lower false confirmations, delay, and wait cost are better.
    Higher confirmation rate is treated as better, but never overrides false-confirmation risk.
    """
    items=list(candidates)
    if len({c.name for c in items}) != len(items):
        raise ValueError("candidate_names_must_be_unique")
    def dominates(a,b):
        no_worse=(a.false_confirmation_rate<=b.false_confirmation_rate and
                  a.detection_delay<=b.detection_delay and a.wait_cost<=b.wait_cost and
                  a.confirmation_rate>=b.confirmation_rate)
        strictly=(a.false_confirmation_rate<b.false_confirmation_rate or
                 a.detection_delay<b.detection_delay or a.wait_cost<b.wait_cost or
                 a.confirmation_rate>b.confirmation_rate)
        return no_worse and strictly
    return [c for c in items if not any(dominates(other,c) for other in items if other!=c)]

def rank_by_risk_profile(candidates: Iterable[Candidate], *, false_confirmation_weight: float,
                         delay_weight: float, wait_weight: float, confirmation_reward: float=0.0):
    """Exploratory transparent score. Results are a shortlist, not an automatic choice."""
    weights=(false_confirmation_weight,delay_weight,wait_weight,confirmation_reward)
    if any(isinstance(w,bool) or not isinstance(w,(int,float)) or w<0 for w in weights):
        raise ValueError("weights_must_be_nonnegative_numeric")
    items=list(candidates)
    if not items: return []
    if len({c.name for c in items}) != len(items): raise ValueError("candidate_names_must_be_unique")
    scored=[]
    for c in items:
        score=(false_confirmation_weight*c.false_confirmation_rate+
               delay_weight*c.detection_delay+wait_weight*c.wait_cost-
               confirmation_reward*c.confirmation_rate)
        scored.append({"candidate":c.name,"exploratory_score":score,"metrics":{
            "false_confirmation_rate":c.false_confirmation_rate,"detection_delay":c.detection_delay,
            "wait_cost":c.wait_cost,"confirmation_rate":c.confirmation_rate}})
    return sorted(scored,key=lambda row:(row["exploratory_score"],row["candidate"]))

def calibration_report(candidates: Iterable[Candidate], profiles: dict[str,dict[str,float]]):
    """Report Pareto candidates and profile rankings without making a selection."""
    items=list(candidates)
    front=pareto_front(items)
    return {"status":"EXPLORATORY_SYNTHETIC_CALIBRATION_NOT_VALIDATION",
        "candidate_count":len(items),"pareto_candidates":[c.name for c in front],
        "profile_rankings":{name:rank_by_risk_profile(items,**weights) for name,weights in profiles.items()},
        "selected_policy":None,"selection_requires_human_review":True,
        "limitations":["synthetic results do not calibrate real-world thresholds",
        "weights encode value judgments","Pareto optimality is not proof of safety",
        "temporal separation/non-overlap do not prove independent evidence"],
        "execution":"NOT_EXECUTED","model_updated":False,"permission_change":"NONE","autonomy_change":"NONE"}
