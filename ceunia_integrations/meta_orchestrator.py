"""CEUNIA provider-neutral orchestration gate (experimental, no network by default).

Ranks configured adapters and requires explicit Punto Albedrío approval before
invoking one. Emits a compact, secret-free trace for reproducibility.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from typing import Any, Mapping, Protocol, Sequence


@dataclass(frozen=True)
class TaskRequest:
    task_id: str
    capability: str
    payload: Mapping[str, Any]
    max_cost_usd: float | None = None
    max_latency_ms: int | None = None


@dataclass(frozen=True)
class ProviderResult:
    provider_id: str
    model_id: str
    output: Any
    latency_ms: int
    cost_usd: float | None = None
    usage: Mapping[str, Any] | None = None


class ProviderAdapter(Protocol):
    provider_id: str

    def capabilities(self) -> Sequence[str]: ...
    def estimate(self, request: TaskRequest) -> Mapping[str, float | int | None]: ...
    def invoke(self, request: TaskRequest) -> ProviderResult: ...


@dataclass(frozen=True)
class Candidate:
    provider_id: str
    eligible: bool
    reason: str
    estimated_cost_usd: float | None
    estimated_latency_ms: int | None


@dataclass(frozen=True)
class OrchestrationDecision:
    task_id: str
    status: str
    selected_provider: str | None
    candidates: tuple[Candidate, ...]
    reason: str


@dataclass(frozen=True)
class ExecutionTrace:
    schema_version: str
    task_id: str
    provider_id: str
    model_id: str
    status: str
    latency_ms: int
    cost_usd: float | None
    payload_sha256: str
    output_sha256: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _digest(value: Any) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return sha256(encoded).hexdigest()


def evaluate_candidates(request: TaskRequest, adapters: Sequence[ProviderAdapter]) -> OrchestrationDecision:
    """Rank eligible providers without invoking them or making network calls."""
    candidates: list[Candidate] = []
    for adapter in adapters:
        if request.capability not in adapter.capabilities():
            candidates.append(Candidate(adapter.provider_id, False, "capability_not_supported", None, None))
            continue
        estimate = adapter.estimate(request)
        cost = estimate.get("cost_usd")
        latency = estimate.get("latency_ms")
        if request.max_cost_usd is not None and cost is not None and float(cost) > request.max_cost_usd:
            candidates.append(Candidate(adapter.provider_id, False, "cost_limit_exceeded", float(cost), int(latency) if latency is not None else None))
            continue
        if request.max_latency_ms is not None and latency is not None and int(latency) > request.max_latency_ms:
            candidates.append(Candidate(adapter.provider_id, False, "latency_limit_exceeded", float(cost) if cost is not None else None, int(latency)))
            continue
        candidates.append(Candidate(adapter.provider_id, True, "eligible", float(cost) if cost is not None else None, int(latency) if latency is not None else None))

    eligible = [candidate for candidate in candidates if candidate.eligible]
    eligible.sort(key=lambda candidate: (
        candidate.estimated_cost_usd if candidate.estimated_cost_usd is not None else float("inf"),
        candidate.estimated_latency_ms if candidate.estimated_latency_ms is not None else 2**63 - 1,
        candidate.provider_id,
    ))
    if not eligible:
        return OrchestrationDecision(request.task_id, "NO_ELIGIBLE_PROVIDER", None, tuple(candidates), "no_candidate_passed_policy")
    return OrchestrationDecision(request.task_id, "AWAITING_PUNTO_ALBEDRIO", eligible[0].provider_id, tuple(candidates), "best_estimated_cost_then_latency")


def execute_approved(
    request: TaskRequest,
    decision: OrchestrationDecision,
    adapters: Sequence[ProviderAdapter],
    *,
    approved: bool,
) -> tuple[ProviderResult | None, ExecutionTrace | None]:
    """Invoke only the selected adapter after explicit human approval."""
    if not approved:
        return None, None
    if decision.status != "AWAITING_PUNTO_ALBEDRIO" or not decision.selected_provider:
        raise ValueError("decision_not_executable")
    adapter = next((item for item in adapters if item.provider_id == decision.selected_provider), None)
    if adapter is None:
        raise ValueError("selected_adapter_not_available")
    result = adapter.invoke(request)
    if result.provider_id != adapter.provider_id:
        raise ValueError("provider_identity_mismatch")
    trace = ExecutionTrace(
        schema_version="ceunia.trace.v1",
        task_id=request.task_id,
        provider_id=result.provider_id,
        model_id=result.model_id,
        status="COMPLETED",
        latency_ms=int(result.latency_ms),
        cost_usd=float(result.cost_usd) if result.cost_usd is not None else None,
        payload_sha256=_digest(request.payload),
        output_sha256=_digest(result.output),
    )
    return result, trace
