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

    def test_ambiguous_intent_requires_discovery(self):
        plan = compile_workflow("crear una web y automatizar comercio")
        self.assertEqual(plan.status, "DISCOVERY_REQUIRED")

    def test_word_boundaries_prevent_false_positive(self):
        plan = compile_workflow("preparar un webinar")
        self.assertEqual(plan.status, "DISCOVERY_REQUIRED")

    def test_accented_alias_resolves(self):
        plan = compile_workflow("crear una página web")
        self.assertEqual(plan.status, "PLAN_READY")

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

    def test_duplicate_task_ids_rejected(self):
        tasks = (TaskSpec("a", "x", "A"), TaskSpec("a", "y", "B"))
        with self.assertRaisesRegex(ValueError, "duplicate_task_id"):
            _topological_order(tasks)


if __name__ == "__main__":
    unittest.main()
