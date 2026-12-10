"""Tests for the integrated CEUNIA runtime."""
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
import time

from core.runtime import CEUNIAEngine


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.temp.name, "runtime.sqlite3")
        self.engine = CEUNIAEngine(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def test_empty_input_holds(self):
        result = self.engine.run("   ")
        self.assertEqual(result.decision.action, "HOLD")
        self.assertEqual(result.status, "HELD")

    def test_oversized_input_holds(self):
        result = self.engine.run("x" * 4001)
        self.assertEqual(result.decision.reason, "input_exceeds_size_limit")

    def test_classifies_code_request(self):
        result = self.engine.run("Revisá este código Python")
        self.assertEqual(result.task_type, "code")

    def test_missing_handler_fails_closed(self):
        result = self.engine.run("Analizá esta hipótesis")
        self.assertEqual(result.status, "WAITING_FOR_CAPABILITY")
        self.assertEqual(result.decision.action, "HOLD")
        self.assertFalse(result.output["external_model_called"])

    def test_registered_local_handler_runs(self):
        self.engine.register_handler("analysis", lambda task, kind: {
            "task_type": kind, "characters": len(task)
        })
        result = self.engine.run("Analizá el sistema", "analysis")
        self.assertEqual(result.status, "COMPLETED")
        self.assertEqual(result.decision.action, "CONTINUE")
        self.assertEqual(result.output["result"]["task_type"], "analysis")

    def test_duplicate_is_conserved_not_reexecuted(self):
        calls = []
        self.engine.register_handler("general", lambda task, kind: calls.append(task) or {"ok": True})
        first = self.engine.run("estado del sistema", "general")
        second = self.engine.run("estado del sistema", "general")
        self.assertEqual(first.status, "COMPLETED")
        self.assertEqual(second.status, "CONSERVED")
        self.assertEqual(len(calls), 1)

    def test_persistence_without_raw_text(self):
        secret_like_text = "texto privado de prueba que no debe persistirse"
        self.engine.run(secret_like_text, "general")
        reopened = CEUNIAEngine(self.db)
        rows = reopened.history()
        self.assertEqual(len(rows), 1)
        self.assertNotIn(secret_like_text, str(rows))
        self.assertEqual(rows[0]["fingerprint"], CEUNIAEngine.fingerprint(secret_like_text))
        self.assertFalse(reopened.metrics()["raw_task_text_persisted"])

    def test_metrics_report_real_counts(self):
        self.engine.run("hola", "general")
        self.engine.run("hola", "general")
        metrics = self.engine.metrics()
        self.assertEqual(metrics["total_events"], 2)
        self.assertEqual(metrics["conserved"], 1)
        self.assertEqual(metrics["waiting_for_capability"], 1)

    def test_concurrent_duplicate_is_reserved_once(self):
        calls = []
        def handler(task, kind):
            calls.append(task)
            time.sleep(0.05)
            return {"ok": True}
        self.engine.register_handler("general", handler)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(
                lambda _: self.engine.run("solicitud concurrente", "general"),
                range(2)
            ))
        self.assertEqual(len(calls), 1)
        self.assertEqual(sorted(r.status for r in results), ["COMPLETED", "CONSERVED"])

    def test_invalid_requested_task_type_falls_back_safely(self):
        result = self.engine.run("solicitud", 123)
        self.assertEqual(result.task_type, "general")

    def test_health_reports_local_only_capabilities(self):
        health = self.engine.health()
        self.assertEqual(health["status"], "READY")
        self.assertEqual(health["external_model_adapters"], 0)
        self.assertFalse(health["external_actions_enabled"])

    def test_history_limit_is_validated(self):
        with self.assertRaises(ValueError):
            self.engine.history(0)


if __name__ == "__main__":
    unittest.main()
