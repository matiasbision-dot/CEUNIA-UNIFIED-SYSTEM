"""Evidence-based quality gates for integration and fusion proposals.

This module evaluates measured candidate outcomes against a baseline.
It does not connect providers, execute changes, or authorize external effects.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class IntegrationMetrics:
    """Comparable measurements from the same workload and observation window."""

    success_rate: float
    p95_latency_ms: float
    cost_per_1000_operations_usd: float


@dataclass(frozen=True)
class IntegrationEvidence:
    """Quality evidence plus baseline/candidate measurements."""

    compatibility: float
    contract_coverage: float
    reliability: float
    error_rate: float
    security_review_passed: bool
    provenance_complete: bool
    baseline: IntegrationMetrics
    candidate: IntegrationMetrics


@dataclass(frozen=True)
class QualityGateResult:
    eligible: bool
    quality_score: float
    blockers: tuple[str, ...]
    improvements: tuple[str, ...]
    regressions: tuple[str, ...]


# Hard floors are deliberately explicit and independently inspectable.
MIN_COMPATIBILITY = 0.90
MIN_CONTRACT_COVERAGE = 0.95
MIN_RELIABILITY = 0.99
MAX_ERROR_RATE = 0.01
MAX_RELATIVE_REGRESSION = 0.05


def _valid_rate(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}_must_be_numeric")
    if not isfinite(value) or not 0 <= value <= 1:
        raise ValueError(f"{name}_must_be_between_zero_and_one")


def _valid_nonnegative(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}_must_be_numeric")
    if not isfinite(value) or value < 0:
        raise ValueError(f"{name}_must_be_nonnegative_finite")


def _validate_metrics(prefix: str, metrics: IntegrationMetrics) -> None:
    if not isinstance(metrics, IntegrationMetrics):
        raise ValueError(f"{prefix}_metrics_required")
    _valid_rate(f"{prefix}_success_rate", metrics.success_rate)
    _valid_nonnegative(f"{prefix}_p95_latency_ms", metrics.p95_latency_ms)
    _valid_nonnegative(
        f"{prefix}_cost_per_1000_operations_usd",
        metrics.cost_per_1000_operations_usd,
    )


def evaluate_integration_quality(evidence: IntegrationEvidence) -> QualityGateResult:
    """Fail closed unless quality floors and observable net-benefit criteria pass.

    A candidate may regress by at most 5% on an individual operational metric,
    but must improve at least one metric by more than 1%. No weighted average
    can conceal a failed security, provenance, compatibility, or reliability gate.
    """
    if not isinstance(evidence, IntegrationEvidence):
        raise ValueError("integration_evidence_required")

    for name in ("compatibility", "contract_coverage", "reliability", "error_rate"):
        _valid_rate(name, getattr(evidence, name))
    if not isinstance(evidence.security_review_passed, bool):
        raise ValueError("security_review_passed_must_be_boolean")
    if not isinstance(evidence.provenance_complete, bool):
        raise ValueError("provenance_complete_must_be_boolean")
    _validate_metrics("baseline", evidence.baseline)
    _validate_metrics("candidate", evidence.candidate)

    blockers: list[str] = []
    if evidence.compatibility < MIN_COMPATIBILITY:
        blockers.append("compatibility_below_0_90")
    if evidence.contract_coverage < MIN_CONTRACT_COVERAGE:
        blockers.append("contract_coverage_below_0_95")
    if evidence.reliability < MIN_RELIABILITY:
        blockers.append("reliability_below_0_99")
    if evidence.error_rate > MAX_ERROR_RATE:
        blockers.append("error_rate_above_0_01")
    if not evidence.security_review_passed:
        blockers.append("security_review_not_passed")
    if not evidence.provenance_complete:
        blockers.append("provenance_incomplete")

    baseline = evidence.baseline
    candidate = evidence.candidate
    comparisons = (
        ("success_rate", baseline.success_rate, candidate.success_rate, True),
        ("p95_latency_ms", baseline.p95_latency_ms, candidate.p95_latency_ms, False),
        (
            "cost_per_1000_operations_usd",
            baseline.cost_per_1000_operations_usd,
            candidate.cost_per_1000_operations_usd,
            False,
        ),
    )
    improvements: list[str] = []
    regressions: list[str] = []

    for name, before, after, higher_is_better in comparisons:
        if before == after:
            continue
        if higher_is_better:
            delta = (after - before) / max(abs(before), 1e-12)
            improved = after > before and delta > 0.01
            regressed = after < before and abs(delta) > MAX_RELATIVE_REGRESSION
        else:
            if before == 0:
                improved = False
                regressed = after > 0
            else:
                delta = (before - after) / before
                improved = after < before and delta > 0.01
                regressed = after > before and (after - before) / before > MAX_RELATIVE_REGRESSION
        if improved:
            improvements.append(name)
        if regressed:
            regressions.append(name)

    if regressions:
        blockers.append("operational_regression_above_5_percent")
    if not improvements:
        blockers.append("no_observable_improvement_above_1_percent")

    # Score is descriptive only; eligibility is determined by explicit gates.
    quality_score = round(
        100 * (
            evidence.compatibility
            + evidence.contract_coverage
            + evidence.reliability
            + (1 - evidence.error_rate)
        ) / 4,
        2,
    )
    return QualityGateResult(
        eligible=not blockers,
        quality_score=quality_score,
        blockers=tuple(blockers),
        improvements=tuple(improvements),
        regressions=tuple(regressions),
    )
