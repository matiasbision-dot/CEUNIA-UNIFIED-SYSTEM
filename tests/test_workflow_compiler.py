import unittest

from core.workflow_compiler import TaskSpec, _topological_order, compile_workflow


class WorkflowCompilerTests(unittest.TestCase):
    def test_website_plan_is_ordered_and_gated(self):
        plan = compile_workflow("Quiero crear una página web")
        self.assertEqual(plan.status, "PLAN_READY")
        self.assertEqual(plan.execution_order[0], "discover")
        self.assertEqual(plan.execution_order[-1], "verify")
        self.assertIn("human_approval_required:publish", plan.blockers)
        self.assertEqual(len(plan.plan_hash), 64)

    def test_commerce_workflow_requires_supervised_pilot(self):
        plan = compile_workflow("automatizar comercio")
        self.assertIn("human_approval_required:pilot", plan.blockers)
        self.assertIn("human_approval_required:notifications", plan.blockers)

    def test_repository_workflow_gates_merge(self):
        plan = compile_workflow("crear un repositorio de software")
        self.assertIn("human_approval_required:merge", plan.blockers)

    def test_unknown_intent_requires_discovery_instead_of_guessing(self):
        plan = compile_workflow("organizar una mudanza interprovincial")
        self.assertEqual(plan.status, "DISCOVERY_REQUIRED")
        self.assertEqual(plan.tasks, ())
        self.assertIn("capability_discovery_required", plan.blockers)

    def test_hash_is_deterministic_for_same_intent(self):
        first = compile_workflow("website")
        second = compile_workflow("website")
        self.assertEqual(first.plan_hash, second.plan_hash)

    def test_empty_intent_rejected(self):
        with self.assertRaises(ValueError):
            compile_workflow(" ")

    def test_cycles_rejected(self):
        tasks = (
            TaskSpec("a", "x", "A", ("b",)),
            TaskSpec("b", "x", "B", ("a",)),
        )
        with self.assertRaisesRegex(ValueError, "cycle"):
            _topological_order(tasks)

    def test_unknown_dependency_rejected(self):
        tasks = (TaskSpec("a", "x", "A", ("missing",)),)
        with self.assertRaisesRegex(ValueError, "unknown_dependency"):
            _topological_order(tasks)


if __name__ == "__main__":
    unittest.main()
