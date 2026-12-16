"""CEUNIA universal capability contract and consultative meta-router.

This module ranks declared capabilities. It does not invoke tools, grant permissions,
claim consciousness, or learn from unverified outcomes.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, Mapping, Sequence


class PARecommendation(str, Enum):
    CONTINUE = "CONTINUE"
    TRANSFORM = "TRANSFORM"
    WAIT = "WAIT"


@dataclass(frozen=True)
class Capability:
    capability_id: str
    provider_id: str
    domains: frozenset[str]
    skills: frozenset[str]
    quality: float
    reliability: float
    cost_units: float
    latency_ms: float
    evidence_count: int
    authorized_scopes: frozenset[str] = field(default_factory=frozenset)
    available: bool = True

    def __post_init__(self) -> None:
        if not self.capability_id or not self.provider_id:
            raise ValueError("capability_id and provider_id are required")
        for name in ("quality", "reliability"):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1")
        if self.cost_units < 0 or self.latency_ms < 0 or self.evidence_count < 0:
            raise ValueError("cost, latency and evidence_count cannot be negative")


@dataclass(frozen=True)
class Task:
    task_id: str
    domain: str
    required_skills: frozenset[str]
    required_scope: str | None = None
    max_cost_units: float | None = None
    max_latency_ms: float | None = None

    def __post_init__(self) -> None:
        if not self.task_id or not self.domain:
            raise ValueError("task_id and domain are required")
        if self.max_cost_units is not None and self.max_cost_units < 0:
            raise ValueError("max_cost_units cannot be negative")
        if self.max_latency_ms is not None and self.max_latency_ms < 0:
            raise ValueError("max_latency_ms cannot be negative")


@dataclass(frozen=True)
class CandidateEvaluation:
    capability_id: str
    eligible: bool
    score: float | None
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class RoutingRecommendation:
    task_id: str
    recommendation: PARecommendation
    ranked_candidates: tuple[CandidateEvaluation, ...]
    selected_capability_id: str | None
    execution_authorized: bool = False


def evaluate_candidate(task: Task, capability: Capability) -> CandidateEvaluation:
    reasons: list[str] = []
    if not capability.available:
        reasons.append("provider_unavailable")
    if task.domain not in capability.domains:
        reasons.append("domain_mismatch")
    missing = task.required_skills - capability.skills
    if missing:
        reasons.append("missing_skills:" + ",".join(sorted(missing)))
    if task.required_scope and task.required_scope not in capability.authorized_scopes:
        reasons.append("scope_not_authorized")
    if task.max_cost_units is not None and capability.cost_units > task.max_cost_units:
        reasons.append("cost_limit_exceeded")
    if task.max_latency_ms is not None and capability.latency_ms > task.max_latency_ms:
        reasons.append("latency_limit_exceeded")
    if reasons:
        return CandidateEvaluation(capability.capability_id, False, None, tuple(reasons))

    # Transparent baseline utility. Weights are policy parameters, not learned facts.
    score = (
        0.40 * capability.quality
        + 0.35 * capability.reliability
        + 0.15 * (1.0 / (1.0 + capability.cost_units))
        + 0.10 * (1.0 / (1.0 + capability.latency_ms / 1000.0))
    )
    if capability.evidence_count == 0:
        reasons.append("no_performance_evidence")
    return CandidateEvaluation(capability.capability_id, True, score, tuple(reasons))


def recommend_route(
    task: Task,
    capabilities: Iterable[Capability],
    *,
    minimum_evidence: int = 1,
    minimum_score: float = 0.50,
) -> RoutingRecommendation:
    if minimum_evidence < 0 or not 0.0 <= minimum_score <= 1.0:
        raise ValueError("invalid routing thresholds")
    # Materialize once so generator inputs are evaluated consistently.
    capability_list = tuple(capabilities)
    by_id = {c.capability_id: c for c in capability_list}
    if len(by_id) != len(capability_list):
        raise ValueError("duplicate_capability_id")
    evaluations = [evaluate_candidate(task, c) for c in capability_list]
    evaluations.sort(key=lambda item: (
        item.score is None,
        -(item.score or 0.0),
        item.capability_id,
    ))
    eligible = [e for e in evaluations if e.eligible and e.score is not None]
    selected = None
    recommendation = PARecommendation.WAIT
    if eligible:
        best = eligible[0]
        capability = by_id[best.capability_id]
        if capability.evidence_count < minimum_evidence or best.score < minimum_score:
            recommendation = PARecommendation.TRANSFORM
        else:
            recommendation = PARecommendation.CONTINUE
            selected = best.capability_id
    return RoutingRecommendation(
        task_id=task.task_id,
        recommendation=recommendation,
        ranked_candidates=tuple(evaluations),
        selected_capability_id=selected,
        execution_authorized=False,
    )
