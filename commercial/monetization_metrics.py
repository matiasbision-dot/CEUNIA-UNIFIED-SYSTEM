"""Auditable CEUNIA commercial metrics from explicitly recorded opportunities.

Amounts are aggregated only within one declared currency. Collected revenue is
kept separate from quotes and invoices; pipeline value is never reported as cash.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Iterable


STAGES = {"lead", "qualified", "proposal", "won", "lost"}


@dataclass(frozen=True)
class Opportunity:
    opportunity_id: str
    stage: str
    currency: str
    quoted_amount: Decimal = Decimal("0")
    invoiced_amount: Decimal = Decimal("0")
    collected_amount: Decimal = Decimal("0")
    direct_cost: Decimal = Decimal("0")
    proposal_date: date | None = None
    first_cash_date: date | None = None
    recurring: bool = False

    def __post_init__(self) -> None:
        if not self.opportunity_id.strip():
            raise ValueError("opportunity_id_required")
        if self.stage not in STAGES:
            raise ValueError("stage_invalid")
        if not self.currency.strip():
            raise ValueError("currency_required")
        for field in ("quoted_amount", "invoiced_amount", "collected_amount", "direct_cost"):
            value = getattr(self, field)
            if not isinstance(value, Decimal) or not value.is_finite() or value < 0:
                raise ValueError(f"{field}_must_be_nonnegative_decimal")
        if self.collected_amount > self.invoiced_amount:
            raise ValueError("collected_exceeds_invoiced")
        if self.first_cash_date and not self.proposal_date:
            raise ValueError("proposal_date_required_for_cash_cycle")
        if self.first_cash_date and self.proposal_date and self.first_cash_date < self.proposal_date:
            raise ValueError("cash_date_precedes_proposal_date")
        if not isinstance(self.recurring, bool):
            raise ValueError("recurring_must_be_boolean")


def _decimal(value: object, field: str) -> Decimal:
    try:
        result = Decimal(str(value if value not in (None, "") else "0"))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field}_invalid_decimal") from exc
    if not result.is_finite() or result < 0:
        raise ValueError(f"{field}_must_be_nonnegative")
    return result


def opportunity_from_row(row: dict[str, str]) -> Opportunity:
    def parse_date(value: str | None) -> date | None:
        return date.fromisoformat(value) if value else None

    return Opportunity(
        opportunity_id=row.get("opportunity_id", ""),
        stage=row.get("stage", ""),
        currency=row.get("currency", ""),
        quoted_amount=_decimal(row.get("quoted_amount"), "quoted_amount"),
        invoiced_amount=_decimal(row.get("invoiced_amount"), "invoiced_amount"),
        collected_amount=_decimal(row.get("collected_amount"), "collected_amount"),
        direct_cost=_decimal(row.get("direct_cost"), "direct_cost"),
        proposal_date=parse_date(row.get("proposal_date")),
        first_cash_date=parse_date(row.get("first_cash_date")),
        recurring=str(row.get("recurring", "")).strip().lower() in {"1", "true", "yes"},
    )


def summarize(opportunities: Iterable[Opportunity]) -> dict[str, object]:
    items = tuple(opportunities)
    ids = [item.opportunity_id for item in items]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_opportunity_id")
    currencies = {item.currency for item in items}
    if len(currencies) > 1:
        raise ValueError("mixed_currencies_require_separate_reports")

    total = len(items)
    proposals = sum(item.stage in {"proposal", "won", "lost"} for item in items)
    wins = sum(item.stage == "won" for item in items)
    recurring_wins = sum(item.stage == "won" and item.recurring for item in items)
    quoted = sum((item.quoted_amount for item in items), Decimal("0"))
    invoiced = sum((item.invoiced_amount for item in items), Decimal("0"))
    collected = sum((item.collected_amount for item in items), Decimal("0"))
    costs = sum((item.direct_cost for item in items), Decimal("0"))
    margin = collected - costs
    cycles = [
        (item.first_cash_date - item.proposal_date).days
        for item in items if item.first_cash_date and item.proposal_date
    ]

    return {
        "opportunities": total,
        "proposals": proposals,
        "wins": wins,
        "recurring_wins": recurring_wins,
        "proposal_to_win_rate": (wins / proposals) if proposals else None,
        "quoted_pipeline": quoted,
        "invoiced_revenue": invoiced,
        "collected_revenue": collected,
        "direct_costs": costs,
        "contribution_margin_on_collected": margin,
        "contribution_margin_rate": (margin / collected) if collected else None,
        "average_days_proposal_to_first_cash": (sum(cycles) / len(cycles)) if cycles else None,
        "currency": next(iter(currencies)) if currencies else None,
        "cash_basis": True,
    }
