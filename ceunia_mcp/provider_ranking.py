"""Deterministic, fail-closed provider ranking for CEUNIA INTER-IA Ω2.

This module evaluates caller-supplied provider metadata only. It performs no
network calls and never invokes a provider or authorizes an external action.
"""
from __future__ import annotations

from math import isfinite
from typing import Any, Mapping, Sequence


def _number(value: Any, field: str, *, minimum: float, maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field}_must_be_numeric")
    result = float(value)
    if not isfinite(result) or result < minimum or (maximum is not None and result > maximum):
        raise ValueError(f"{field}_out_of_range")
    return result


def rank_providers(
    *,
    task_id: str,
    capability: str,
    candidates: Sequence[Mapping[str, Any]],
    max_cost_usd: float,
    max_latency_ms: int,
    max_risk: float = 0.5,
) -> dict[str, Any]:
    """Rank candidates using quality, cost, latency and risk; no execution."""
    if not isinstance(task_id, str) or not task_id.strip() or len(task_id) > 128:
        raise ValueError("task_id_invalid")
    if not isinstance(capability, str) or not capability.strip() or len(capability) > 128:
        raise ValueError("capability_invalid")
    budget = _number(max_cost_usd, "max_cost_usd", minimum=0.000001)
    latency_limit = _number(max_latency_ms, "max_latency_ms", minimum=1)
    risk_limit = _number(max_risk, "max_risk", minimum=0, maximum=1)
    if not isinstance(candidates, Sequence) or isinstance(candidates, (str, bytes)) or not candidates:
        raise ValueError("candidates_must_be_nonempty_array")

    seen: set[str] = set()
    evaluated: list[dict[str, Any]] = []
    for item in candidates:
        if not isinstance(item, Mapping):
            raise ValueError("candidate_must_be_object")
        provider = item.get("provider_id")
        if not isinstance(provider, str) or not provider.strip() or len(provider) > 128:
            raise ValueError("provider_id_invalid")
        if provider in seen:
            raise ValueError("duplicate_provider_id")
        seen.add(provider)
        supported = item.get("capabilities")
        if not isinstance(supported, list) or any(not isinstance(x, str) for x in supported):
            raise ValueError("capabilities_must_be_string_array")
        missing = [name for name in ("estimated_cost_usd", "estimated_latency_ms", "quality_score", "risk_score") if name not in item]
        if missing:
            evaluated.append({"provider_id": provider, "eligible": False, "reason": "missing_estimate:" + ",".join(missing), "score": None})
            continue
        cost = _number(item["estimated_cost_usd"], "estimated_cost_usd", minimum=0)
        latency = _number(item["estimated_latency_ms"], "estimated_latency_ms", minimum=1)
        quality = _number(item["quality_score"], "quality_score", minimum=0, maximum=1)
        risk = _number(item["risk_score"], "risk_score", minimum=0, maximum=1)
        reasons = []
        if capability not in supported:
            reasons.append("capability_not_supported")
        if cost > budget:
            reasons.append("cost_limit_exceeded")
        if latency > latency_limit:
            reasons.append("latency_limit_exceeded")
        if risk > risk_limit:
            reasons.append("risk_limit_exceeded")
        eligible = not reasons
        score = round(
            quality * 0.50
            + (1 - cost / budget) * 0.20
            + (1 - latency / latency_limit) * 0.15
            + (1 - risk) * 0.15,
            6,
        ) if eligible else None
        evaluated.append({
            "provider_id": provider,
            "eligible": eligible,
            "reason": "eligible" if eligible else ",".join(reasons),
            "estimated_cost_usd": cost,
            "estimated_latency_ms": int(latency),
            "quality_score": quality,
            "risk_score": risk,
            "score": score,
        })

    eligible = sorted(
        (item for item in evaluated if item["eligible"]),
        key=lambda item: (-item["score"], item["provider_id"]),
    )
    return {
        "task_id": task_id,
        "status": "AWAITING_PUNTO_ALBEDRIO" if eligible else "NO_ELIGIBLE_PROVIDER",
        "recommended_provider": eligible[0]["provider_id"] if eligible else None,
        "ranking": eligible,
        "excluded": [item for item in evaluated if not item["eligible"]],
        "score_weights": {"quality": 0.50, "cost": 0.20, "latency": 0.15, "risk": 0.15},
        "execution_authorized": False,
        "external_execution_performed": False,
        "estimate_warning": "Scores depend on supplied estimates; benchmark and verify before live routing.",
    }
