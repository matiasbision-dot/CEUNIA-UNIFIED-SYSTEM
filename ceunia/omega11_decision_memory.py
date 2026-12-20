"""CEUNIA Ω11: append-only decision memory and descriptive recurrence analysis.

This module records reviewed decision episodes. It does not train models, infer causality,
change policies, grant permissions, or alter autonomy.
"""
from dataclasses import dataclass, asdict
from collections import Counter, defaultdict
from typing import Iterable
from datetime import datetime

VALID_ACTIONS={"OBSERVE","WAIT","CONFIRM","ABSTAIN","ESCALATE","ACT"}
VALID_OUTCOMES={"SUPPORTED","UNSUPPORTED","INCONCLUSIVE","NOT_APPLICABLE"}

@dataclass(frozen=True)
class Episode:
    episode_id: str
    decision_id: str
    context_tag: str
    action: str
    outcome: str
    evidence_ids: tuple[str,...]
    reviewer: str
    reviewed_at: str
    notes: str

    def validate(self):
        required=(self.episode_id,self.decision_id,self.context_tag,self.reviewer,self.reviewed_at,self.notes)
        if any(not isinstance(x,str) or not x.strip() for x in required):
            raise ValueError("required_text_fields_missing")
        if not isinstance(self.action, str) or self.action not in VALID_ACTIONS:
            raise ValueError("invalid_action")
        if not isinstance(self.outcome, str) or self.outcome not in VALID_OUTCOMES:
            raise ValueError("invalid_outcome")
        if (not isinstance(self.evidence_ids, tuple)
                or any(not isinstance(x,str) or not x.strip() for x in self.evidence_ids)):
            raise ValueError("evidence_ids_must_be_tuple_of_nonempty_strings")
        if len(set(self.evidence_ids)) != len(self.evidence_ids):
            raise ValueError("duplicate_evidence_ids")
        try:
            parsed = datetime.fromisoformat(self.reviewed_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("reviewed_at_must_be_iso_timestamp") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("reviewed_at_must_include_timezone")
        return True

class DecisionMemory:
    """In-memory append-only ledger. Persistence and cryptographic integrity are out of scope."""
    def __init__(self):
        self._episodes=[]

    @property
    def episodes(self):
        return tuple(self._episodes)

    def append(self, episode: Episode):
        if not isinstance(episode, Episode):
            raise ValueError("episode_must_be_Episode")
        episode.validate()
        if any(e.episode_id==episode.episode_id for e in self._episodes):
            raise ValueError("episode_id_must_be_unique")
        self._episodes.append(episode)
        return len(self._episodes)

    def analyze(self, *, minimum_recurrence: int=2):
        if isinstance(minimum_recurrence,bool) or not isinstance(minimum_recurrence,int) or minimum_recurrence<2:
            raise ValueError("minimum_recurrence_must_be_integer_at_least_2")
        groups=defaultdict(list)
        for e in self._episodes:
            # Context/action/outcome signature is descriptive, not causal.
            groups[(e.context_tag,e.action,e.outcome)].append(e)
        recurrent=[]
        for (context,action,outcome), rows in sorted(groups.items()):
            if len(rows)>=minimum_recurrence:
                recurrent.append({"context_tag":context,"action":action,"outcome":outcome,
                    "count":len(rows),"episode_ids":[r.episode_id for r in rows],
                    "interpretation":"RECURRENT_DESCRIPTIVE_PATTERN_REQUIRES_REVIEW"})
        outcome_counts=dict(Counter(e.outcome for e in self._episodes))
        return {
            "status":"DESCRIPTIVE_MEMORY_ANALYSIS_ONLY",
            "episode_count":len(self._episodes),
            "outcome_counts":outcome_counts,
            "recurrent_patterns":recurrent,
            "learning_candidates":[],
            "automatic_learning":False,
            "limitations":[
                "In-memory ledger is not durable across process restarts",
                "No cryptographic tamper evidence or external timestamping",
                "Repeated signatures do not establish causality or generalizability",
                "Reviewer and evidence quality require independent assessment",
                "No model or policy update is performed"
            ],
            "guardrails":{"model_updated":False,"policy_changed":False,
                "permissions_changed":False,"autonomy_changed":False,"external_action_taken":False}
        }

def export_records(memory: DecisionMemory):
    """Return a serialization-friendly snapshot; caller owns storage and access controls."""
    if not isinstance(memory, DecisionMemory):
        raise ValueError("memory_must_be_DecisionMemory")
    return {"format":"CEUNIA_OMEGA11_DECISION_MEMORY_V1",
            "records":[asdict(e) for e in memory.episodes],
            "record_count":len(memory.episodes),
            "append_only_api":True,
            "durability":"NOT_PROVIDED",
            "integrity_proof":"NOT_PROVIDED"}
