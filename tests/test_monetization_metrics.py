import unittest
from datetime import date
from decimal import Decimal

from commercial.monetization_metrics import Opportunity, opportunity_from_row, summarize


class MonetizationMetricsTests(unittest.TestCase):
    def test_pipeline_distinguishes_quote_invoice_and_cash(self):
        item = Opportunity(
            "OP-001", "won", "USD", Decimal("5000"), Decimal("5000"),
            Decimal("2500"), Decimal("700"), date(2026, 12, 1),
            date(2026, 12, 5), True,
        )
        result = summarize([item])
        self.assertEqual(result["quoted_pipeline"], Decimal("5000"))
        self.assertEqual(result["invoiced_revenue"], Decimal("5000"))
        self.assertEqual(result["collected_revenue"], Decimal("2500"))
        self.assertEqual(result["contribution_margin_on_collected"], Decimal("1800"))
        self.assertEqual(result["average_days_proposal_to_first_cash"], 4)

    def test_no_proposals_yields_no_conversion_rate(self):
        item = Opportunity("OP-002", "lead", "ARS")
        self.assertIsNone(summarize([item])["proposal_to_win_rate"])

    def test_duplicate_opportunity_rejected(self):
        item = Opportunity("OP-003", "lead", "ARS")
        with self.assertRaisesRegex(ValueError, "duplicate_opportunity_id"):
            summarize([item, item])

    def test_mixed_currencies_rejected(self):
        with self.assertRaisesRegex(ValueError, "mixed_currencies"):
            summarize([
                Opportunity("OP-004", "lead", "ARS"),
                Opportunity("OP-005", "lead", "USD"),
            ])

    def test_cash_cannot_exceed_invoice(self):
        with self.assertRaisesRegex(ValueError, "collected_exceeds_invoiced"):
            Opportunity("OP-006", "won", "ARS", collected_amount=Decimal("100"))

    def test_cash_cycle_requires_valid_dates(self):
        with self.assertRaisesRegex(ValueError, "cash_date_precedes"):
            Opportunity(
                "OP-007", "won", "ARS", proposal_date=date(2026, 12, 8),
                first_cash_date=date(2026, 12, 7),
            )

    def test_csv_row_parser(self):
        item = opportunity_from_row({
            "opportunity_id": "OP-008", "stage": "won", "currency": "ARS",
            "quoted_amount": "100000", "invoiced_amount": "100000",
            "collected_amount": "50000", "direct_cost": "10000",
            "proposal_date": "2026-12-01", "first_cash_date": "2026-12-03",
            "recurring": "yes",
        })
        self.assertTrue(item.recurring)
        self.assertEqual(item.collected_amount, Decimal("50000"))


if __name__ == "__main__":
    unittest.main()
