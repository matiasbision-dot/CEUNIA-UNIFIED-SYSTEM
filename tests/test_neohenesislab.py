import tempfile
import unittest
from pathlib import Path

from neohenesislab.core import NeohenesisLab


class NeohenesisLabTests(unittest.TestCase):
    def test_pipeline_generates_four_options_and_no_action(self):
        lab = NeohenesisLab()
        result = lab.run("Siento incertidumbre y quiero comprender lo que sucede.")
        self.assertEqual(len(result["possibilities"]), 4)
        self.assertFalse(result["decision"]["execution_performed"])
        self.assertFalse(result["point_albedrio"]["execution_authorized"])

    def test_authorization_requires_selected_option_and_human_approval(self):
        lab = NeohenesisLab()
        result = lab.run("Quiero explorar una posibilidad.", selected_option="P2",
                         human_authorized=True)
        self.assertEqual(result["decision"]["status"], "authorized_for_next_step")
        self.assertFalse(result["decision"]["execution_performed"])

    def test_choice_without_authorization_does_not_authorize(self):
        lab = NeohenesisLab()
        result = lab.run("Quiero explorar.", selected_option="P1",
                         human_authorized=False)
        self.assertFalse(result["point_albedrio"]["execution_authorized"])

    def test_empty_input_rejected(self):
        with self.assertRaises(ValueError):
            NeohenesisLab().run("   ")

    def test_hash_chain_and_jsonl_journal(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "memory" / "cycles.jsonl"
            lab = NeohenesisLab(path)
            lab.run("Primera experiencia.")
            lab.run("Segunda experiencia.")
            self.assertTrue(lab.verify_chain()["verified"])
            self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
