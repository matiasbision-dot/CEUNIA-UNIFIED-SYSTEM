import ast
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "Untitled130.ipynb"


def load_embedded_benchmark():
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    code = "\n".join(
        "".join(cell.get("source", []))
        for cell in notebook.get("cells", [])
        if cell.get("cell_type") == "code"
    )
    outer = ast.parse(code)
    for node in ast.walk(outer):
        if isinstance(node, ast.Assign):
            if any(isinstance(t, ast.Name) and t.id == "benchmark_code"
                   for t in node.targets):
                if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                    return code, ast.parse(node.value.value)
    raise AssertionError("benchmark_code string not found in notebook")


class TestUntitled130CausalOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook_source, cls.benchmark = load_embedded_benchmark()
        cls.run_ceunia = next(
            node for node in cls.benchmark.body
            if isinstance(node, ast.FunctionDef) and node.name == "run_ceunia"
        )

    def test_warmup_and_oos_decide_before_current_error_update(self):
        loops = [
            node for node in self.run_ceunia.body
            if isinstance(node, ast.For)
        ]
        self.assertGreaterEqual(len(loops), 2)

        for label, loop in zip(("warmup", "oos"), loops[:2]):
            nodes = list(ast.walk(loop))
            decide_lines = [
                n.lineno for n in nodes
                if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr == "decide"
                and isinstance(n.func.value, ast.Name)
                and n.func.value.id == "ceunia"
            ]
            prediction_lines = [
                n.lineno for n in nodes
                if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "prediction"
                        for t in n.targets)
            ]
            update_lines = [
                n.lineno for n in nodes
                if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr == "append"
                and isinstance(n.func.value, ast.Subscript)
                and isinstance(n.func.value.value, ast.Name)
                and n.func.value.value.id == "candidate_history"
            ]

            with self.subTest(stage=label):
                self.assertTrue(decide_lines, "decision call missing")
                self.assertTrue(prediction_lines, "prediction assignment missing")
                self.assertTrue(update_lines, "history update missing")
                self.assertLess(min(decide_lines), min(prediction_lines))
                self.assertLess(min(prediction_lines), min(update_lines))

    def test_decision_call_does_not_receive_current_target(self):
        loops = [
            node for node in self.run_ceunia.body
            if isinstance(node, ast.For)
        ]
        for label, loop in zip(("warmup", "oos"), loops[:2]):
            decide = next(
                n for n in ast.walk(loop)
                if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr == "decide"
                and isinstance(n.func.value, ast.Name)
                and n.func.value.id == "ceunia"
            )
            current_target_reads = [
                n for n in ast.walk(decide)
                if isinstance(n, ast.Subscript)
                and isinstance(n.value, ast.Name) and n.value.id == "y"
                and isinstance(n.slice, ast.Name) and n.slice.id == "t"
            ]
            with self.subTest(stage=label):
                self.assertEqual(current_target_reads, [])

    def test_automatic_git_push_is_absent(self):
        self.assertNotIn("git push", self.notebook_source.lower())


if __name__ == "__main__":
    unittest.main()
