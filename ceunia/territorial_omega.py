"""CEUNIA TERRITORIAL Ω1: deterministic synthetic multi-agent simulator.

No GPS, personal data, external services, or real-world actions.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable

class PAAction(str, Enum):
    CONTINUE = "continue"
    COOPERATE = "cooperate"
    WAIT = "wait"
    STOP = "stop"

@dataclass(frozen=True)
class Territory:
    territory_id: str
    capacity: int
    activity: str
    def __post_init__(self):
        if not self.territory_id.strip() or self.capacity < 1:
            raise ValueError("territory_id must be non-empty and capacity positive")

@dataclass
class DotAgent:
    agent_id: str
    home_territory: str
    interests: set[str] = field(default_factory=set)
    permissions: set[str] = field(default_factory=set)
    reliability: float = 0.8
    autonomy_level: int = 1
    def __post_init__(self):
        if not self.agent_id.strip() or not self.home_territory.strip():
            raise ValueError("agent_id and home_territory must not be empty")
        if not 0 <= self.reliability <= 1 or self.autonomy_level not in range(5):
            raise ValueError("reliability must be 0..1 and autonomy_level 0..4")

@dataclass(frozen=True)
class Proposal:
    agent_id: str
    territory_id: str
    activity: str
    participants: int = 1
    confidence: float = 1.0
    risk: float = 0.0
    requires_permission: str = "participate"

@dataclass(frozen=True)
class Evaluation:
    action: PAAction
    reason: str
    eligible: bool
    utility: float
    record: dict[str, object]

class TerritorialEngine:
    def __init__(self, territories: Iterable[Territory], agents: Iterable[DotAgent]):
        self.territories = {t.territory_id: t for t in territories}
        self.agents = {a.agent_id: a for a in agents}
        if not self.territories or not self.agents:
            raise ValueError("at least one territory and agent are required")
        for a in self.agents.values():
            if a.home_territory not in self.territories:
                raise ValueError(f"unknown home territory for {a.agent_id}")
        self.events: list[dict[str, object]] = []

    def evaluate(self, p: Proposal) -> Evaluation:
        a, t = self.agents.get(p.agent_id), self.territories.get(p.territory_id)
        if a is None or t is None:
            raise ValueError("unknown agent or territory")
        if p.participants < 1 or not 0 <= p.confidence <= 1 or not 0 <= p.risk <= 1:
            raise ValueError("participants must be positive; confidence and risk must be 0..1")
        permission = p.requires_permission in a.permissions
        capacity = p.participants <= t.capacity
        interest = p.activity in a.interests
        utility = round(.40*a.reliability + .25*p.confidence + .20*float(interest) + .15*(1-p.risk), 4)
        if not permission:
            action, reason, eligible = PAAction.STOP, "permission_missing", False
        elif p.risk >= .75:
            action, reason, eligible = PAAction.STOP, "risk_threshold_exceeded", False
        elif not capacity:
            action, reason, eligible = PAAction.WAIT, "territory_capacity_exceeded", False
        elif p.confidence < .55:
            action, reason, eligible = PAAction.WAIT, "insufficient_confidence", False
        elif not interest:
            action, reason, eligible = PAAction.COOPERATE, "seek_matching_participant", True
        else:
            action, reason, eligible = PAAction.CONTINUE, "proposal_within_constraints", True
        record = {"agent_id": p.agent_id, "territory_id": p.territory_id, "activity": p.activity,
                  "action": action.value, "reason": reason, "eligible": eligible, "utility": utility,
                  "permission_checked": p.requires_permission, "risk": p.risk, "confidence": p.confidence}
        self.events.append(record)
        return Evaluation(action, reason, eligible, utility, record)

    def metrics(self) -> dict[str, int | float]:
        n = len(self.events)
        counts = {a.value: 0 for a in PAAction}
        for e in self.events:
            counts[str(e["action"])] += 1
        return {"proposals": n, "continue": counts["continue"], "cooperate": counts["cooperate"],
                "wait": counts["wait"], "stop": counts["stop"],
                "eligible_rate": round(sum(bool(e["eligible"]) for e in self.events)/n, 4) if n else 0.0}

def demo():
    territories = [Territory("plaza-a", 8, "social"), Territory("club-b", 12, "music"), Territory("lab-c", 4, "research")]
    agents = [DotAgent("dot-host", "plaza-a", {"social","music"}, {"participate"}, .92, 2),
              DotAgent("dot-research", "lab-c", {"research"}, {"participate"}, .88, 1),
              DotAgent("dot-guest", "club-b", {"music"}, set(), .75, 0)]
    engine = TerritorialEngine(territories, agents)
    proposals = [Proposal("dot-host","plaza-a","social",4,.95,.05),
                 Proposal("dot-research","lab-c","research",3,.90,.10),
                 Proposal("dot-guest","club-b","music",2,.90,.05),
                 Proposal("dot-host","club-b","social",20,.90,.10)]
    return {"evaluations":[engine.evaluate(p).record for p in proposals], "metrics":engine.metrics()}

if __name__ == "__main__":
    import json
    print(json.dumps(demo(), indent=2, ensure_ascii=False))
