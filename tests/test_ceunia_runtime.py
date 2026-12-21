import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from core.adapters import Capability, DemoAdapter, Quote
from ceunia.runtime import CEUNIALedger, CEUNIAEngine


class CEUNIAEngineTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)

    def adapter(self, name, price, eta, *, available=True):
        capability = Capability(name, "food", "Mar del Plata", True, False, "sandbox")
        quote = Quote(name, price, "ARS", eta, available, "fixture-local", "sandbox")
        return DemoAdapter(capability, quote)

    def test_integrated_pipeline_records_all_stages_and_never_executes(self):
        ledger = CEUNIALedger()
        engine = CEUNIAEngine(ledger)
        result = engine.evaluate(
            intent="pizza", region="Mar del Plata",
            adapters=[self.adapter("A", 8500, 25), self.adapter("B", 9200, 18)],
            occurred_at=self.now,
        )
        self.assertEqual(result.status, "READY_FOR_USER_CONFIRMATION")
        self.assertEqual(result.pa_recommendation, "RECONSIDER_AND_REQUEST_HUMAN_CONFIRMATION")
        self.assertFalse(result.execution_performed)
        trace = ledger.trace(result.trace_id)
        self.assertEqual(len(trace), 5)
        self.assertEqual(trace[-1]["event_type"], "runtime.evolution_review")
        self.assertTrue(ledger.verify_chain()["valid"])
        ledger.close()

    def test_empty_provider_set_abstains_and_is_audited(self):
        ledger = CEUNIALedger()
        result = CEUNIAEngine(ledger).evaluate(
            intent="taxi", region="Mar del Plata", adapters=[], occurred_at=self.now
        )
        self.assertEqual(result.status, "ABSTAIN")
        self.assertEqual(result.pa_recommendation, "ABSTAIN")
        self.assertFalse(result.execution_performed)
        self.assertTrue(ledger.verify_chain()["valid"])
        ledger.close()

    def test_invalid_input_rejected(self):
        engine = CEUNIAEngine()
        with self.assertRaises(ValueError):
            engine.evaluate(intent=" ", region="Mar del Plata", adapters=[])
        with self.assertRaises(ValueError):
            engine.evaluate(intent="taxi", region="Mar del Plata", adapters=[],
                            occurred_at=datetime(2026, 12, 21))

    def test_ledger_persists_across_reopen(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ceunia.sqlite"
            ledger = CEUNIALedger(path)
            engine = CEUNIAEngine(ledger)
            result = engine.evaluate(
                intent="taxi", region="Mar del Plata", adapters=[], occurred_at=self.now
            )
            ledger.close()
            reopened = CEUNIALedger(path)
            self.assertEqual(len(reopened.trace(result.trace_id)), 5)
            self.assertTrue(reopened.verify_chain()["valid"])
            reopened.close()

    def test_tampering_is_detected(self):
        ledger = CEUNIALedger()
        engine = CEUNIAEngine(ledger)
        engine.evaluate(intent="taxi", region="Mar del Plata", adapters=[], occurred_at=self.now)
        ledger._db.execute(
            "UPDATE runtime_events SET payload_json=? WHERE sequence=1",
            ('{"tampered":true}',),
        )
        ledger._db.commit()
        result = ledger.verify_chain()
        self.assertFalse(result["valid"])
        self.assertEqual(result["reason"], "event_hash_mismatch")
        ledger.close()


if __name__ == "__main__":
    unittest.main()
