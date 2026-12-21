"""CEUNIA contracts for power allocation and serendipity lifecycle."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
import json, math
from typing import Iterable
from .neogenesis_runtime import EvidenceLevel, NeogenesisRuntime

class DiscoveryStatus(str, Enum):
    UNVERIFIED="unverified"; VERIFIED="verified"; REFUTED="refuted"; INCONCLUSIVE="inconclusive"

@dataclass(frozen=True)
class PowerSnapshot:
    fixed_capacity: float
    dynamic_capacity: float
    fixed_allocated: float
    dynamic_allocated: float
    unit: str
    def __post_init__(self):
        vals=(self.fixed_capacity,self.dynamic_capacity,self.fixed_allocated,self.dynamic_allocated)
        if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(float(v)) or v<0 for v in vals):
            raise ValueError("power_values_must_be_finite_nonnegative")
        if not isinstance(self.unit,str) or not self.unit.strip(): raise ValueError("power_unit_required")
        if self.fixed_allocated>self.fixed_capacity: raise ValueError("fixed_allocation_exceeds_capacity")
        if self.dynamic_allocated>self.dynamic_capacity: raise ValueError("dynamic_allocation_exceeds_capacity")
    @property
    def fixed_reserve(self): return float(self.fixed_capacity-self.fixed_allocated)
    @property
    def dynamic_reserve(self): return float(self.dynamic_capacity-self.dynamic_allocated)
    @property
    def total_utilization(self):
        cap=self.fixed_capacity+self.dynamic_capacity
        return (self.fixed_allocated+self.dynamic_allocated)/cap if cap else None

@dataclass(frozen=True)
class PowerAllocationChange:
    before: PowerSnapshot
    after: PowerSnapshot
    rationale: str
    expected_outcome: str
    evidence_refs: tuple[str,...]=()
    def __post_init__(self):
        if self.before.unit!=self.after.unit: raise ValueError("power_allocation_units_must_match")
        if not self.rationale.strip(): raise ValueError("metapower_rationale_required")
        if not self.expected_outcome.strip(): raise ValueError("metapower_expected_outcome_required")
        if any(not isinstance(x,str) or not x.strip() for x in self.evidence_refs): raise ValueError("invalid_evidence_reference")

@dataclass(frozen=True)
class DiscoveryRecord:
    discovery_id: str
    observed_at: str
    domain: str
    description: str
    unexpected: bool
    novelty: float
    relevance: float
    status: DiscoveryStatus|str=DiscoveryStatus.UNVERIFIED
    verification_method: str=""
    evidence_refs: tuple[str,...]=()
    adopted_by: tuple[str,...]=()
    adoption_evidence_refs: tuple[str,...]=()
    def __post_init__(self):
        for n in ("discovery_id","observed_at","domain","description"):
            if not isinstance(getattr(self,n),str) or not getattr(self,n).strip(): raise ValueError(n+"_required")
        for n in ("novelty","relevance"):
            v=getattr(self,n)
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(float(v)) or not 0<=v<=1:
                raise ValueError(n+"_must_be_between_0_and_1")
        s=self.status.value if isinstance(self.status,DiscoveryStatus) else str(self.status)
        if s not in {x.value for x in DiscoveryStatus}: raise ValueError("unsupported_discovery_status")
        if s=="verified" and (not self.verification_method.strip() or not self.evidence_refs):
            raise ValueError("verified_discovery_requires_method_and_evidence")
        for seq in (self.evidence_refs,self.adopted_by,self.adoption_evidence_refs):
            if any(not isinstance(x,str) or not x.strip() for x in seq): raise ValueError("invalid_evidence_reference")
        if self.adopted_by and not self.adoption_evidence_refs: raise ValueError("institutional_adoption_requires_evidence")
    @property
    def is_verified_serendipity(self):
        s=self.status.value if isinstance(self.status,DiscoveryStatus) else self.status
        return self.unexpected and s=="verified"
    @property
    def is_institutional_serendipity(self):
        return self.is_verified_serendipity and bool(self.adopted_by) and bool(self.adoption_evidence_refs)

@dataclass(frozen=True)
class MetaSerendipityMetrics:
    explorations:int; detected:int; verified:int; refuted:int; total_cost:float; cost_unit:str
    def __post_init__(self):
        c=(self.explorations,self.detected,self.verified,self.refuted)
        if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in c): raise ValueError("discovery_counts_must_be_nonnegative_integers")
        if self.detected>self.explorations or self.verified+self.refuted>self.detected: raise ValueError("discovery_counts_are_inconsistent")
        if isinstance(self.total_cost,bool) or not isinstance(self.total_cost,(int,float)) or not math.isfinite(float(self.total_cost)) or self.total_cost<0: raise ValueError("discovery_cost_must_be_finite_nonnegative")
        if not isinstance(self.cost_unit,str) or not self.cost_unit.strip(): raise ValueError("discovery_cost_unit_required")
    @property
    def validation_precision(self):
        n=self.verified+self.refuted; return self.verified/n if n else None
    @property
    def discovery_yield(self): return self.verified/self.explorations if self.explorations else None
    @property
    def false_discovery_rate(self):
        n=self.verified+self.refuted; return self.refuted/n if n else None
    @property
    def cost_per_verified_discovery(self): return self.total_cost/self.verified if self.verified else None

def record_power_snapshot(runtime:NeogenesisRuntime,*,event_id:str,occurred_at:str,snapshot:PowerSnapshot,evidence_refs:Iterable[str]=()):
    p={"capability":"power","fixed_capacity":snapshot.fixed_capacity,"dynamic_capacity":snapshot.dynamic_capacity,
       "fixed_allocated":snapshot.fixed_allocated,"dynamic_allocated":snapshot.dynamic_allocated,
       "fixed_reserve":snapshot.fixed_reserve,"dynamic_reserve":snapshot.dynamic_reserve,
       "total_utilization":snapshot.total_utilization,"unit":snapshot.unit}
    return runtime.observe(event_id=event_id,occurred_at=occurred_at,content=json.dumps(p,sort_keys=True,separators=(",",":")),
                           evidence_level=EvidenceLevel.PROVISIONAL,evidence_refs=evidence_refs)

def record_metapower_change(runtime:NeogenesisRuntime,*,event_id:str,occurred_at:str,change:PowerAllocationChange):
    p={"capability":"metapower","before":change.before.__dict__,"after":change.after.__dict__,
       "rationale":change.rationale,"expected_outcome":change.expected_outcome,
       "authorization_status":"not_granted","execution_status":"not_executed"}
    return runtime.hypothesize(event_id=event_id,occurred_at=occurred_at,
        content=json.dumps(p,sort_keys=True,separators=(",",":")),evidence_refs=change.evidence_refs)

def record_discovery(runtime:NeogenesisRuntime,*,record:DiscoveryRecord):
    s=record.status.value if isinstance(record.status,DiscoveryStatus) else record.status
    p={"capability":"serendipity","discovery_id":record.discovery_id,"domain":record.domain,
       "description":record.description,"unexpected":record.unexpected,"novelty":record.novelty,
       "relevance":record.relevance,"status":s,"verification_method":record.verification_method,
       "verified_serendipity":record.is_verified_serendipity,
       "institutional_serendipity":record.is_institutional_serendipity,
       "adopted_by":list(record.adopted_by),"adoption_evidence_refs":list(record.adoption_evidence_refs)}
    level=EvidenceLevel.VERIFIED if record.is_verified_serendipity else EvidenceLevel.NEGATIVE if s=="refuted" else EvidenceLevel.PROVISIONAL
    return runtime.observe(event_id="discovery-"+record.discovery_id,occurred_at=record.observed_at,
        content=json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=False),
        evidence_level=level,evidence_refs=record.evidence_refs+record.adoption_evidence_refs)

def record_metaserendipity_assessment(runtime:NeogenesisRuntime,*,event_id:str,occurred_at:str,
                                      metrics:MetaSerendipityMetrics,evidence_refs:Iterable[str]=()):
    p={"capability":"metaserendipity","explorations":metrics.explorations,"detected":metrics.detected,
       "verified":metrics.verified,"refuted":metrics.refuted,"validation_precision":metrics.validation_precision,
       "discovery_yield":metrics.discovery_yield,"false_discovery_rate":metrics.false_discovery_rate,
       "total_cost":metrics.total_cost,"cost_unit":metrics.cost_unit,
       "cost_per_verified_discovery":metrics.cost_per_verified_discovery,
       "promotion_authorized":False,"limitations":["domain-specific denominators required","metrics do not establish causal discovery capability"]}
    return runtime.evaluate(event_id=event_id,occurred_at=occurred_at,
        content=json.dumps(p,sort_keys=True,separators=(",",":")),evidence_level=EvidenceLevel.PROVISIONAL,evidence_refs=evidence_refs)
