"""Bridge CEUNIA MISI-Ω intent contracts into the existing ONECLICK quote flow.

This adapter reuses the established catalog and proposal path. It only prepares
a local, reviewable quote; it never contacts a provider, submits an order or pays.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime

from ceunia.intent_semantics import IntentContract
from core.catalog import CatalogSnapshot
from core.oneclick_flow import IntakeResult, prepare_order


LOCAL_QUOTE_PERMISSIONS = frozenset({
    "read_catalog_snapshot",
    "prepare_local_quote",
})


@dataclass(frozen=True)
class OneClickPreparation:
    intent_id: str
    original_expression: str
    objective: str
    expected_result: str
    intake: IntakeResult
    authorization_scope: str = "LOCAL_CATALOG_READ_AND_QUOTE_PREPARATION"
    external_execution_authorized: bool = False
    execution_status: str = "NOT_EXECUTED"


def prepare_from_intent(
    contract: IntentContract,
    *,
    catalog: CatalogSnapshot,
    product_id: str,
    fulfillment: str | None,
    destination_id: str | None,
    now: datetime,
    max_catalog_age_seconds: int,
    merchant_available: bool,
    modifiers: tuple[str, ...] = (),
    budget_limit: Decimal | None = None,
) -> OneClickPreparation:
    """Translate an explicit MISI-Ω contract into the existing quote workflow.

    Both local capabilities must be declared in the contract. These permissions
    do not imply provider connectivity, order submission, reservation or payment.
    """
    if not isinstance(contract, IntentContract):
        raise TypeError("contract_must_be_IntentContract")

    errors = contract.validate()
    if errors:
        intake = IntakeResult(
            "NOT_READY",
            reason="intent_contract_incomplete:" + ",".join(errors),
        )
    else:
        missing = sorted(LOCAL_QUOTE_PERMISSIONS - set(contract.permissions))
        if missing:
            intake = IntakeResult(
                "NOT_AUTHORIZED",
                reason="explicit_local_permissions_required:" + ",".join(missing),
            )
        else:
            intake = prepare_order(
                contract.original_expression,
                catalog=catalog,
                product_id=product_id,
                fulfillment=fulfillment,
                destination_id=destination_id,
                now=now,
                max_catalog_age_seconds=max_catalog_age_seconds,
                merchant_available=merchant_available,
                modifiers=modifiers,
                budget_limit=budget_limit,
            )

    return OneClickPreparation(
        intent_id=contract.intent_id,
        original_expression=contract.original_expression,
        objective=contract.objective,
        expected_result=contract.expected_result,
        intake=intake,
    )
