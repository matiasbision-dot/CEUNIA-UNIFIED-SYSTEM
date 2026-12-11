"""ONECLICK mobility gate demo using a clearly synthetic Uber quote."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from core.mobility import MobilityQuote, MobilityRequest, assess_mobility_request


def main() -> None:
    now = datetime.now(timezone.utc)
    request = MobilityRequest(
        provider="Uber",
        region="Mar del Plata, Argentina",
        origin_ref="demo-origin",
        destination_ref="demo-destination",
        route_confirmed=True,
    )
    synthetic_quote = MobilityQuote(
        provider="Uber",
        quote_id="SYNTHETIC-ONLY",
        origin_ref="demo-origin",
        destination_ref="demo-destination",
        amount=Decimal("4500.00"),
        currency="ARS",
        source="SYNTHETIC_FIXTURE_NOT_UBER",
        observed_at=now - timedelta(seconds=5),
        expires_at=now + timedelta(minutes=2),
    )
    result = assess_mobility_request(request, synthetic_quote, now=now)
    print("ONECLICK | MOBILITY GATE")
    print(f"Status: {result.status}")
    print(f"Reasons: {', '.join(result.reasons)}")
    print("Quote: SYNTHETIC ONLY, NOT A LIVE UBER FARE")
    print(f"Booking performed: {result.booking_performed}")
    print(f"Payment performed: {result.payment_performed}")


if __name__ == "__main__":
    main()
