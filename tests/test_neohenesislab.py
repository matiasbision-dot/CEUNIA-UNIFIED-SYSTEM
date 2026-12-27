import json
import tempfile
import unittest
from pathlib import Path

from neohenesislab.core import NeohenesisLab


class NeohenesisLabTests(unittest.TestCase):
    def test_pipeline_generates_four_options_without_authorizing_execution(self):
        lab = NeohenesisLab()
        result = lab.run("Siento incertidumbre y quiero comprender lo que sucede.")
        self.assertEqual(len(result["possibilities"]), 4)
        self.assertFalse(result["decision"]["execution_performed"])
        self.assertFalse(result["point_albedrio"]["execution_authorized"])
        self.assertNotIn("original_text", result["representation"])

    def test_caller_asserted_approval_is_not_execution_authorization(self):
        lab = NeohenesisLab()
        result = lab.run("Quiero explorar una posibilidad.", selected_option="P2",
                         human_authorized=True)
        self.assertTrue(result["decision"]["caller_asserted_approval"])
        self.assertEqual(result["decision"]["status"], "choice_recorded_not_authorized")
        self.assertFalse(result["point_albedrio"]["execution_authorized"])
        self.assertFalse(result["decision"]["execution_performed"])

    def test_choice_without_caller_approval_does_not_authorize(self):
        lab = NeohenesisLab()
        result = lab.run("Quiero explorar.", selected_option="P1",
                         human_authorized=False)
        self.assertFalse(result["decision"]["caller_asserted_approval"])
        self.assertFalse(result["point_albedrio"]["execution_authorized"])

    def test_empty_and_non_text_input_rejected(self):
        with self.assertRaises(ValueError):
            NeohenesisLab().run("   ")
        with self.assertRaises(TypeError):
            NeohenesisLab().run(None)

    def test_raw_input_is_not_written_to_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "memory" / "cycles.jsonl"
            raw = "Mi experiencia privada: esperanza y transformación."
            lab = NeohenesisLab(path)
            result = lab.run(raw)
            persisted = path.read_text(encoding="utf-8")
            self.assertNotIn(raw, persisted)
            self.assertNotIn("original_text", persisted)
            self.assertEqual(result["input_sha256"], lab.represent(raw)["input_sha256"])

    def test_persisted_chain_verifies_after_new_instance(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "memory" / "cycles.jsonl"
            lab = NeohenesisLab(path)
            lab.run("Primera experiencia.")
            lab.run("Segunda experiencia.")
            self.assertTrue(lab.verify_chain()["verified"])
            restarted = NeohenesisLab(path)
            verified = restarted.verify_chain()
            self.assertTrue(verified["verified"])
            self.assertEqual(verified["cycles_checked"], 2)

    def test_append_after_restart_preserves_existing_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cycles.jsonl"
            first = NeohenesisLab(path)
            first.run("Primera experiencia.")
            restarted = NeohenesisLab(path)
            restarted.run("Segunda experiencia después del reinicio.")
            verified = NeohenesisLab(path).verify_chain()
            self.assertTrue(verified["verified"])
            self.assertEqual(verified["cycles_checked"], 2)

    def test_corrupt_journal_blocks_new_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cycles.jsonl"
            path.write_text('{"broken": true}\\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "journal_integrity_error"):
                NeohenesisLab(path)

    def test_tampered_journal_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cycles.jsonl"
            lab = NeohenesisLab(path)
            lab.run("Una experiencia.")
            record = json.loads(path.read_text(encoding="utf-8"))
            record["decision"]["selected_option"] = "P4"
            path.write_text(json.dumps(record) + "\n", encoding="utf-8")
            self.assertEqual(
                NeohenesisLab(path).verify_chain()["reason"],
                "record_hash_mismatch",
            )

    def test_unknown_option_rejected(self):
        with self.assertRaises(ValueError):
            NeohenesisLab().run("Experiencia.", selected_option="P99")


if __name__ == "__main__":
    unittest.main()
