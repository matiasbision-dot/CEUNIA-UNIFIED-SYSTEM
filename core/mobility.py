"""ONECLICK mobility quote gate.

This module prepares a passenger-ride proposal for review. It does not call
Uber, obtain live prices, request a driver, book a trip, or process payment.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
import re


@dataclass(frozen=True)
class MobilityRequest:
    provider: str
    region: str
    origin_ref: str | None
    destination_ref: str | None
    route_confirmed: bool = False


@dataclass(frozen=True)
class MobilityQuote:
    provider: str
    quote_id: str
    origin_ref: str
    destination_ref: str
    amount: Decimal
    currency: str
    source: str
    observed_at: datetime
    expires_at: datetime


@dataclass(frozen=True)
class MobilityAssessment:
    status: str
    reasons: tuple[str, ...] = ()
    ready_for_review: bool = False
    booking_performed: bool = False
    payment_performed: bool = False


def _aware(value: datetime) -> bool:
    return value.tzinfo is not None and value.utcoffset() is not None


def assess_mobility_request(
    request: MobilityRequest,
    quote: MobilityQuote | None,
    *,
    now: datetime,
    max_quote_age_seconds: int = 120,
) -> MobilityAssessment:
    """Validate route and quote freshness; never book or charge."""
    if not isinstance(now, datetime) or not _aware(now):
        raise ValueError("now_must_be_timezone_aware")
    if isinstance(max_quote_age_seconds, bool) or not isinstance(max_quote_age_seconds, int) or max_quote_age_seconds < 0:
        raise ValueError("max_quote_age_seconds_must_be_non_negative_integer")
    if not request.provider.strip() or not request.region.strip():
        return MobilityAssessment("NEEDS_DETAILS", ("provider_and_region_required",))
    if not request.origin_ref or not request.origin_ref.strip():
        return MobilityAssessment("NEEDS_DETAILS", ("origin_required",))
    if not request.destination_ref or not request.destination_ref.strip():
        return MobilityAssessment("NEEDS_DETAILS", ("destination_required",))
    if request.origin_ref.strip() == request.destination_ref.strip():
        return MobilityAssessment("NEEDS_DETAILS", ("origin_and_destination_must_differ",))
    if not request.route_confirmed:
        return MobilityAssessment("ROUTE_CONFIRMATION_REQUIRED", ("user_must_confirm_origin_and_destination",))
    if quote is None:
        return MobilityAssessment("LIVE_QUOTE_REQUIRED", ("no_provider_quote_available",))
    if not quote.provider.strip() or quote.provider.casefold() != request.provider.casefold():
        return MobilityAssessment("INVALID_QUOTE", ("provider_mismatch",))
    if quote.origin_ref != request.origin_ref or quote.destination_ref != request.destination_ref:
        return MobilityAssessment("INVALID_QUOTE", ("quote_route_mismatch",))
    if not quote.quote_id.strip() or not quote.source.strip():
        return MobilityAssessment("INVALID_QUOTE", ("quote_identity_and_source_required",))
    if not isinstance(quote.amount, Decimal) or not quote.amount.is_finite() or quote.amount <= 0:
        return MobilityAssessment("INVALID_QUOTE", ("quote_amount_must_be_positive_finite_decimal",))
    if not re.fullmatch(r"[A-Z]{3}", quote.currency):
        return MobilityAssessment("INVALID_QUOTE", ("currency_must_be_iso_4217_code",))
    if not _aware(quote.observed_at) or not _aware(quote.expires_at):
        return MobilityAssessment("INVALID_QUOTE", ("quote_timestamps_must_be_timezone_aware",))
    age = (now - quote.observed_at).total_seconds()
    if age < 0 or age > max_quote_age_seconds:
        return MobilityAssessment("STALE_QUOTE", ("quote_outside_freshness_window",))
    if quote.expires_at <= now:
        return MobilityAssessment("STALE_QUOTE", ("quote_expired",))
    return MobilityAssessment(
        "READY_FOR_REVIEW",
        ("quote_validated_not_booked_not_paid",),
        ready_for_review=True,
        booking_performed=False,
        payment_performed=False,
    )
