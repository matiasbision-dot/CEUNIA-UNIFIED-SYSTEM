"""ONECLICK passenger-mobility quote gate.

Validates a provider-supplied quote for review. This module never calls a
provider, requests a driver, books a trip, or processes payment.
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


def _nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _aware(value: object) -> bool:
    return (
        isinstance(value, datetime)
        and value.tzinfo is not None
        and value.utcoffset() is not None
    )


def assess_mobility_request(
    request: MobilityRequest,
    quote: MobilityQuote | None,
    *,
    now: datetime,
    max_quote_age_seconds: int = 120,
) -> MobilityAssessment:
    """Fail closed on malformed, mismatched, stale or unconfirmed ride data."""
    if not _aware(now):
        raise ValueError("now_must_be_timezone_aware")
    if (
        isinstance(max_quote_age_seconds, bool)
        or not isinstance(max_quote_age_seconds, int)
        or max_quote_age_seconds < 0
    ):
        raise ValueError("max_quote_age_seconds_must_be_non_negative_integer")
    if not isinstance(request, MobilityRequest):
        raise ValueError("mobility_request_required")
    if not _nonblank(request.provider) or not _nonblank(request.region):
        return MobilityAssessment("NEEDS_DETAILS", ("provider_and_region_required",))
    if not _nonblank(request.origin_ref):
        return MobilityAssessment("NEEDS_DETAILS", ("origin_required",))
    if not _nonblank(request.destination_ref):
        return MobilityAssessment("NEEDS_DETAILS", ("destination_required",))

    origin = request.origin_ref.strip()
    destination = request.destination_ref.strip()
    if origin == destination:
        return MobilityAssessment("NEEDS_DETAILS", ("origin_and_destination_must_differ",))
    if not isinstance(request.route_confirmed, bool) or not request.route_confirmed:
        return MobilityAssessment(
            "ROUTE_CONFIRMATION_REQUIRED",
            ("user_must_confirm_origin_and_destination",),
        )
    if quote is None:
        return MobilityAssessment("LIVE_QUOTE_REQUIRED", ("no_provider_quote_available",))
    if not isinstance(quote, MobilityQuote):
        return MobilityAssessment("INVALID_QUOTE", ("mobility_quote_type_invalid",))
    if not _nonblank(quote.provider) or quote.provider.strip().casefold() != request.provider.strip().casefold():
        return MobilityAssessment("INVALID_QUOTE", ("provider_mismatch",))
    if not _nonblank(quote.origin_ref) or not _nonblank(quote.destination_ref):
        return MobilityAssessment("INVALID_QUOTE", ("quote_route_required",))
    if quote.origin_ref.strip() != origin or quote.destination_ref.strip() != destination:
        return MobilityAssessment("INVALID_QUOTE", ("quote_route_mismatch",))
    if not _nonblank(quote.quote_id) or not _nonblank(quote.source):
        return MobilityAssessment("INVALID_QUOTE", ("quote_identity_and_source_required",))
    if (
        not isinstance(quote.amount, Decimal)
        or not quote.amount.is_finite()
        or quote.amount <= 0
    ):
        return MobilityAssessment(
            "INVALID_QUOTE",
            ("quote_amount_must_be_positive_finite_decimal",),
        )
    if not isinstance(quote.currency, str) or not re.fullmatch(r"[A-Z]{3}", quote.currency):
        return MobilityAssessment("INVALID_QUOTE", ("currency_must_be_iso_4217_code",))
    if not _aware(quote.observed_at) or not _aware(quote.expires_at):
        return MobilityAssessment(
            "INVALID_QUOTE",
            ("quote_timestamps_must_be_timezone_aware",),
        )
    if quote.expires_at <= quote.observed_at:
        return MobilityAssessment("INVALID_QUOTE", ("quote_expiry_must_follow_observation",))
    age = (now - quote.observed_at).total_seconds()
    if age < 0 or age > max_quote_age_seconds or quote.expires_at <= now:
        return MobilityAssessment("STALE_QUOTE", ("quote_outside_freshness_window_or_expired",))

    return MobilityAssessment(
        "READY_FOR_REVIEW",
        ("quote_validated_not_booked_not_paid",),
        ready_for_review=True,
        booking_performed=False,
        payment_performed=False,
    )
