import tempfile
import unittest
from pathlib import Path

from core.router import CEUNIARouter, AVAILABLE_MODELS
from core.validator import CEUNIAValidator
from mvp.app import CEUNIA_MVP


class RuntimeMVPIntegrationTests(unittest.TestCase):
    def test_router_does_not_advertise_unconfigured_external_models(self):
        router = CEUNIARouter()
        self.assertEqual(AVAILABLE_MODELS, {"local_intake": 1.0})
        self.assertEqual(router.select_model("analysis"), "local_intake")
        history = router.get_history()
        self.assertFalse(history[0]["external_model_invoked"])
        self.assertEqual(history[0]["task_type"], "analysis")

    def test_validator_does_not_claim_semantic_validation_or_low_risk(self):
        validator = CEUNIAValidator()
        result = validator.evaluate("una solicitud")
        self.assertEqual(result["status"], "BASIC_INPUT_CHECKS_PASSED")
        self.assertEqual(result["validation_scope"], "basic_presence_only")
        self.assertEqual(result["risk"], "NOT_ASSESSED")
        self.assertFalse(hasattr(validator, "_risk_check"))

    def test_mvp_uses_integrated_runtime_and_persists_metadata(self):
        with tempfile.TemporaryDirectory() as folder:
            db = str(Path(folder) / "runtime.sqlite3")
            app = CEUNIA_MVP(database_path=db)
            result = app.run("Analizá el flujo de Punto Albedrío", "analysis")
            self.assertEqual(result["route"], "local_intake")
            self.assertEqual(result["task_type"], "analysis")
            self.assertEqual(result["status"], "WAITING_FOR_CAPABILITY")
            self.assertEqual(result["decision"]["action"], "HOLD")
            self.assertFalse(result["output"]["external_model_called"])
            rows = app.get_memory()
            self.assertEqual(len(rows), 1)
            self.assertNotIn("Analizá el flujo de Punto Albedrío", str(rows))


if __name__ == "__main__":
    unittest.main()
