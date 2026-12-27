import ast
import json
import unittest
from pathlib import Path


class ColabInventoryNotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = Path(__file__).resolve().parents[1] / "colab" / "CEUNIA_Integracion_Total_Colab.ipynb"
        cls.notebook = json.loads(cls.path.read_text(encoding="utf-8"))
        cls.code_cells = [
            "\n".join(cell.get("source", []))
            for cell in cls.notebook.get("cells", [])
            if cell.get("cell_type") == "code"
        ]

    def test_notebook_json_and_code_cells_are_unexecuted(self):
        self.assertEqual(self.notebook["nbformat"], 4)
        for cell in self.notebook["cells"]:
            if cell.get("cell_type") == "code":
                self.assertIsNone(cell.get("execution_count"))
                self.assertEqual(cell.get("outputs", []), [])
        self.assertTrue(self.code_cells)

    def test_code_cells_parse_without_dynamic_execution_or_shell_calls(self):
        for source in self.code_cells:
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                func = node.func
                name = func.id if isinstance(func, ast.Name) else (
                    func.attr if isinstance(func, ast.Attribute) else ""
                )
                self.assertNotIn(name, {"exec", "eval", "system", "Popen"})
                if isinstance(func, ast.Attribute) and func.attr == "run":
                    if isinstance(func.value, ast.Name) and func.value.id == "subprocess":
                        self.assertTrue(node.args and isinstance(node.args[0], ast.List))
                        self.assertFalse(any(k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value is True for k in node.keywords))
                        self.assertTrue(any(k.arg == "timeout" for k in node.keywords))

    def test_unknown_source_destination_fails_closed(self):
        source = "\n".join(self.code_cells)
        self.assertIn("Destino existente no reconocido como repositorio Git; no se elimina", source)
        self.assertIn("ROOT = Path('/content/CEUNIA_WORKSPACE')", source)
        self.assertIn("no ejecuta notebooks", self.notebook["cells"][0]["source"][2].lower())


if __name__ == "__main__":
    unittest.main()
