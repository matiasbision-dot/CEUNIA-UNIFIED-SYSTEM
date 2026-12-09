import ast
import json
import unittest
import sys
import math
import types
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
    embedded = {}
    for node in ast.walk(outer):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in {"core_code", "benchmark_code"}:
                    if isinstance(node.value.value, str):
                        embedded[target.id] = node.value.value
    if set(embedded) != {"core_code", "benchmark_code"}:
        raise AssertionError("core_code or benchmark_code string not found in notebook")
    return code, embedded


class TestUntitled130CausalOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook_source, cls.embedded = load_embedded_benchmark()
        cls.benchmark = ast.parse(cls.embedded["benchmark_code"])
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

    def test_full_32_seed_benchmark_is_deterministic(self):
        # Execute the embedded benchmark in an isolated temporary module.
        # The notebook's __main__ file-writing path is deliberately not run.
        module = types.ModuleType("ceunia")
        exec(compile(self.embedded["core_code"], "<embedded-ceunia-core>", "exec"),
             module.__dict__)
        previous = sys.modules.get("ceunia")
        sys.modules["ceunia"] = module
        try:
            namespace = {"__name__": "benchmark_under_test"}
            exec(compile(self.embedded["benchmark_code"],
                         "<embedded-ceunia-benchmark>", "exec"), namespace)
            first = namespace["run_experiment"]()
            second = namespace["run_experiment"]()
        finally:
            if previous is None:
                sys.modules.pop("ceunia", None)
            else:
                sys.modules["ceunia"] = previous

        self.assertEqual(first["protocol"]["seeds"], 32)
        self.assertEqual(first["protocol"]["oos_start"], 520)
        self.assertEqual(len(first["trajectory"]), 32)
        self.assertEqual(first["result_sha256"], second["result_sha256"])
        Path("/tmp/untitled130_causal_benchmark_report.json").write_text(
            json.dumps(first, indent=2, sort_keys=True),
            encoding="utf-8"
        )
        self.assertEqual(set(first["results"]), {
            "Baseline", "Core", "Core+Memory", "Core+Potercia",
            "Core+MetaPotercia", "CEUNIA_TOTAL"
        })
        for name, metrics in first["results"].items():
            with self.subTest(configuration=name):
                self.assertEqual(metrics["seeds"], 32)
                self.assertEqual(len(metrics["seed_hashes"]), 32)
                self.assertTrue(math.isfinite(metrics["mae"]["mean"]))
                self.assertTrue(math.isfinite(metrics["mse"]["mean"]))
                self.assertLessEqual(metrics["mae"]["ci95_low"],
                                     metrics["mae"]["ci95_high"])

    def test_automatic_git_push_is_absent(self):
        self.assertNotIn("git push", self.notebook_source.lower())


if __name__ == "__main__":
    unittest.main()
