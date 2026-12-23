import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

from interia_pilot import (
    CatalogError, CsvCatalog, EventLedger, InterIAPilot, Request
)

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 11, 12, 0, tzinfo=timezone.utc)


class CatalogTests(unittest.TestCase):
    def test_loads_catalog_and_hashes_source(self):
        catalog = CsvCatalog.load(ROOT / "catalog.csv")
        self.assertIn("SKU-A100", catalog.items)
        self.assertEqual(len(catalog.source_hash), 64)

    def test_rejects_negative_price(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text(
                "sku,name,price,currency,stock,active,updated_at\n"
                "X,Bad,-1,ARS,2,true,2026-12-11T09:00:00+00:00\n",
                encoding="utf-8"
            )
            with self.assertRaises(CatalogError):
                CsvCatalog.load(path)

    def test_rejects_duplicate_sku(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dup.csv"
            path.write_text(
                "sku,name,price,currency,stock,active,updated_at\n"
                "X,A,1,ARS,2,true,2026-12-11T09:00:00+00:00\n"
                "X,B,2,ARS,3,true,2026-12-11T09:00:00+00:00\n",
                encoding="utf-8"
            )
            with self.assertRaises(CatalogError):
                CsvCatalog.load(path)


class DecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = CsvCatalog.load(ROOT / "catalog.csv")

    def run_case(self, sku, permission=True, trusted=True, age=timedelta(hours=24)):
        pilot = InterIAPilot(max_catalog_age=age)
        return pilot.process(
            Request("TEST-1", "consulta", sku, permission),
            self.catalog, now=NOW, trusted_source=trusted
        )

    def test_valid_item_continues_only_to_draft(self):
        result = self.run_case("SKU-A100")
        self.assertEqual(result["albedrio"]["decision"], "CONTINUE")
        self.assertFalse(result["external_action_executed"])

    def test_missing_permission_waits(self):
        result = self.run_case("SKU-A100", permission=False)
        self.assertEqual(result["albedrio"]["decision"], "WAIT")

    def test_unknown_sku_waits(self):
        result = self.run_case("SKU-Z999")
        self.assertEqual(result["albedrio"]["decision"], "WAIT")

    def test_zero_stock_stops(self):
        result = self.run_case("SKU-B200")
        self.assertEqual(result["albedrio"]["decision"], "STOP")

    def test_inactive_item_stops(self):
        result = self.run_case("SKU-C300")
        self.assertEqual(result["albedrio"]["decision"], "STOP")

    def test_untrusted_source_stops(self):
        result = self.run_case("SKU-A100", trusted=False)
        self.assertEqual(result["albedrio"]["decision"], "STOP")

    def test_stale_catalog_waits(self):
        result = self.run_case("SKU-A100", age=timedelta(hours=1))
        self.assertEqual(result["albedrio"]["decision"], "WAIT")

    def test_missing_sku_waits(self):
        result = self.run_case(None)
        self.assertEqual(result["albedrio"]["decision"], "WAIT")


class LedgerTests(unittest.TestCase):
    def test_hash_chain_detects_tampering(self):
        ledger = EventLedger()
        ledger.append({"operation_id": "A", "decision": "WAIT"})
        ledger.append({"operation_id": "B", "decision": "STOP"})
        self.assertTrue(ledger.verify())
        ledger.events[0]["decision"] = "CONTINUE"
        self.assertFalse(ledger.verify())


if __name__ == "__main__":
    unittest.main()
