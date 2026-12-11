"""Tests for the fail-closed ONECLICK mobility quote gate."""
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from core.mobility import MobilityQuote, MobilityRequest, assess_mobility_request


NOW = datetime(2026, 12, 11, 12, 0, tzinfo=timezone.utc)


def request(**overrides):
    values = dict(
        provider="Uber",
        region="Mar del Plata, Argentina",
        origin_ref="origin-user-confirmed",
        destination_ref="destination-user-confirmed",
        route_confirmed=True,
    )
    values.update(overrides)
    return MobilityRequest(**values)


def quote(**overrides):
    values = dict(
        provider="Uber",
        quote_id="synthetic-quote-001",
        origin_ref="origin-user-confirmed",
        destination_ref="destination-user-confirmed",
        amount=Decimal("4500.00"),
        currency="ARS",
        source="SYNTHETIC_FIXTURE",
        observed_at=NOW - timedelta(seconds=10),
        expires_at=NOW + timedelta(minutes=2),
    )
    values.update(overrides)
    return MobilityQuote(**values)


class MobilityGateTests(unittest.TestCase):
    def test_missing_origin_is_held(self):
        result = assess_mobility_request(request(origin_ref=None), quote(), now=NOW)
        self.assertEqual(result.status, "NEEDS_DETAILS")
        self.assertFalse(result.ready_for_review)

    def test_missing_destination_is_held(self):
        result = assess_mobility_request(request(destination_ref=None), quote(), now=NOW)
        self.assertEqual(result.status, "NEEDS_DETAILS")

    def test_route_requires_user_confirmation(self):
        result = assess_mobility_request(request(route_confirmed=False), quote(), now=NOW)
        self.assertEqual(result.status, "ROUTE_CONFIRMATION_REQUIRED")

    def test_missing_live_quote_is_not_invented(self):
        result = assess_mobility_request(request(), None, now=NOW)
        self.assertEqual(result.status, "LIVE_QUOTE_REQUIRED")

    def test_provider_and_route_must_match(self):
        result = assess_mobility_request(request(), quote(provider="Uber Direct"), now=NOW)
        self.assertEqual(result.status, "INVALID_QUOTE")
        self.assertIn("provider_mismatch", result.reasons)

    def test_stale_quote_is_rejected(self):
        old = quote(observed_at=NOW - timedelta(minutes=5))
        result = assess_mobility_request(request(), old, now=NOW)
        self.assertEqual(result.status, "STALE_QUOTE")

    def test_expired_quote_is_rejected(self):
        expired = quote(expires_at=NOW - timedelta(seconds=1))
        result = assess_mobility_request(request(), expired, now=NOW)
        self.assertEqual(result.status, "STALE_QUOTE")

    def test_valid_quote_is_review_only(self):
        result = assess_mobility_request(request(), quote(), now=NOW)
        self.assertEqual(result.status, "READY_FOR_REVIEW")
        self.assertTrue(result.ready_for_review)
        self.assertFalse(result.booking_performed)
        self.assertFalse(result.payment_performed)

    def test_naive_clock_is_rejected(self):
        with self.assertRaises(ValueError):
            assess_mobility_request(request(), quote(), now=datetime(2026, 12, 11, 12, 0))

    def test_zero_or_negative_amount_is_rejected(self):
        for amount in (Decimal("0"), Decimal("-1")):
            with self.subTest(amount=amount):
                result = assess_mobility_request(request(), quote(amount=amount), now=NOW)
                self.assertEqual(result.status, "INVALID_QUOTE")


if __name__ == "__main__":
    unittest.main()
