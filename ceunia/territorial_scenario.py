"""Deterministic 20-agent synthetic scenario for Territorial Omega 1."""
from __future__ import annotations
import random
from collections import Counter
from dataclasses import dataclass
from ceunia.territorial_omega import DotAgent, Proposal, TerritorialEngine, Territory

ACTIVITIES = ("music", "chess", "tennis", "podcast", "theatre")

@dataclass(frozen=True)
class ScenarioResult:
    agents: int
    communities: int
    territories: int
    proposals: int
    baseline: dict[str, int]
    punto_albedrio: dict[str, int]

def run_scenario(seed: int = 42, proposal_count: int = 100) -> ScenarioResult:
    if proposal_count < 1:
        raise ValueError("proposal_count must be positive")
    rng = random.Random(seed)
    territories = [Territory("plaza", 12, "social"), Territory("club", 18, "music"),
                   Territory("cultural", 10, "culture")]
    agents = []
    for i in range(20):
        community = "community-a" if i < 10 else "community-b"
        interests = {rng.choice(ACTIVITIES), rng.choice(ACTIVITIES)}
        permissions = {"participate"} if i % 5 != 0 else set()
        agents.append(DotAgent(f"dot-{i:02d}", territories[i % 3].territory_id,
                               interests, permissions, round(rng.uniform(.65, .99), 3), i % 5))
    engine = TerritorialEngine(territories, agents)
    baseline = Counter()
    for _ in range(proposal_count):
        agent = rng.choice(agents)
        territory = rng.choice(territories)
        activity = rng.choice(ACTIVITIES)
        participants = rng.randint(1, 20)
        confidence = round(rng.uniform(.25, 1.0), 3)
        risk = round(rng.uniform(0, 1), 3)
        proposal = Proposal(agent.agent_id, territory.territory_id, activity,
                            participants, confidence, risk)
        # Simple baseline: hard constraints only; no confidence/interest review.
        if "participate" not in agent.permissions:
            baseline["stop"] += 1
        elif risk >= .75:
            baseline["stop"] += 1
        elif participants > territory.capacity:
            baseline["wait"] += 1
        else:
            baseline["continue"] += 1
        evaluation = engine.evaluate(proposal)
    return ScenarioResult(20, 2, 3, proposal_count,
                          {k: baseline.get(k, 0) for k in ("continue", "cooperate", "wait", "stop")},
                          {k: int(engine.metrics()[k]) for k in ("continue", "cooperate", "wait", "stop")})

if __name__ == "__main__":
    from dataclasses import asdict
    import json
    print(json.dumps(asdict(run_scenario()), indent=2))
