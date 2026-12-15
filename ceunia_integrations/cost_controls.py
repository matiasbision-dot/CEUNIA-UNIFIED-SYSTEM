"""Fail-closed budget controls for CEUNIA provider operations.

This module performs local policy checks only. It does not contact providers,
enable billing, store credentials, or execute paid operations.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import Enum


class CostDecision(str, Enum):
    ALLOW_FREE = "allow_free"
    ALLOW_PAID = "allow_paid"
    BLOCK_PAID_DISABLED = "block_paid_disabled"
    BLOCK_CONFIRMATION_REQUIRED = "block_confirmation_required"
    BLOCK_BUDGET_EXCEEDED = "block_budget_exceeded"
    BLOCK_INVALID_ESTIMATE = "block_invalid_estimate"


@dataclass(frozen=True)
class BudgetPolicy:
    monthly_limit_usd: Decimal = Decimal("0")
    spent_this_month_usd: Decimal = Decimal("0")
    paid_operations_enabled: bool = False
    require_per_operation_confirmation: bool = True

    def __post_init__(self) -> None:
        for name in ("monthly_limit_usd", "spent_this_month_usd"):
            value = getattr(self, name)
            try:
                normalized = Decimal(str(value))
            except (InvalidOperation, TypeError, ValueError) as exc:
                raise ValueError(f"{name}_must_be_decimal") from exc
            if not normalized.is_finite() or normalized < 0:
                raise ValueError(f"{name}_must_be_nonnegative_finite")
            object.__setattr__(self, name, normalized)


@dataclass(frozen=True)
class BudgetEvaluation:
    decision: CostDecision
    estimated_cost_usd: Decimal
    remaining_budget_usd: Decimal
    reason: str


def evaluate_cost(
    policy: BudgetPolicy,
    estimated_cost_usd: Decimal | str | int | float,
    *,
    user_confirmed: bool = False,
) -> BudgetEvaluation:
    """Evaluate one operation; default policy blocks all paid usage."""
    try:
        estimate = Decimal(str(estimated_cost_usd))
    except (InvalidOperation, TypeError, ValueError):
        estimate = Decimal("-1")

    remaining = max(
        Decimal("0"),
        policy.monthly_limit_usd - policy.spent_this_month_usd,
    )
    if not estimate.is_finite() or estimate < 0:
        return BudgetEvaluation(
            CostDecision.BLOCK_INVALID_ESTIMATE, estimate, remaining,
            "cost_estimate_must_be_nonnegative_finite",
        )
    if estimate == 0:
        return BudgetEvaluation(
            CostDecision.ALLOW_FREE, estimate, remaining, "zero_cost_operation",
        )
    if not policy.paid_operations_enabled:
        return BudgetEvaluation(
            CostDecision.BLOCK_PAID_DISABLED, estimate, remaining,
            "paid_operations_disabled_by_default",
        )
    if policy.require_per_operation_confirmation and not user_confirmed:
        return BudgetEvaluation(
            CostDecision.BLOCK_CONFIRMATION_REQUIRED, estimate, remaining,
            "explicit_per_operation_confirmation_required",
        )
    if policy.spent_this_month_usd + estimate > policy.monthly_limit_usd:
        return BudgetEvaluation(
            CostDecision.BLOCK_BUDGET_EXCEEDED, estimate, remaining,
            "monthly_budget_would_be_exceeded",
        )
    return BudgetEvaluation(
        CostDecision.ALLOW_PAID, estimate, remaining,
        "within_budget_and_explicitly_authorized",
    )
