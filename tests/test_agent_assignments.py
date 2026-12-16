import unittest

from core.agent_assignments import (
    AGENTS, CHAT_ASSIGNMENTS, AgentRegistry, AssignmentStatus,
)


class AgentAssignmentTests(unittest.TestCase):
    def setUp(self):
        self.registry = AgentRegistry()

    def test_agent_ids_are_unique(self):
        self.assertEqual(len({agent.agent_id for agent in AGENTS}), len(AGENTS))

    def test_all_known_chats_have_valid_primary_and_support_agents(self):
        for chat in CHAT_ASSIGNMENTS:
            assigned = self.registry.assign_chat(chat.chat_slug)
            self.assertIn(assigned.primary_agent_id, self.registry.agents)
            for agent_id in assigned.support_agent_ids:
                self.assertIn(agent_id, self.registry.agents)

    def test_chat_assignment_is_deterministic(self):
        expected = self.registry.assign_chat("programa-10k-ft24")
        self.assertEqual(self.registry.assign_chat("programa-10k-ft24"), expected)
        self.assertEqual(expected.primary_agent_id, "AG-10")

    def test_unknown_chat_is_not_silently_guessed(self):
        with self.assertRaisesRegex(KeyError, "chat_not_in_known_inventory"):
            self.registry.assign_chat("chat-not-indexed")

    def test_task_routes_to_specialist(self):
        result = self.registry.assign_task("task-1", "posthog")
        self.assertEqual(result.agent_id, "AG-16")
        self.assertEqual(result.status, AssignmentStatus.ASSIGNED)

    def test_unknown_skill_escalates_to_orchestrator(self):
        result = self.registry.assign_task("task-2", "unregistered-skill")
        self.assertEqual(result.agent_id, "AG-00")
        self.assertEqual(result.status, AssignmentStatus.NEEDS_ROUTING)

    def test_snapshot_never_claims_deployed_agents(self):
        snapshot = self.registry.snapshot()
        self.assertEqual(snapshot["logical_agent_roles"], len(AGENTS))
        self.assertEqual(snapshot["known_chat_fronts"], len(CHAT_ASSIGNMENTS))
        self.assertEqual(snapshot["deployed_agent_instances"], 0)
        self.assertFalse(snapshot["remote_execution_enabled"])

    def test_duplicate_chat_slug_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate_chat_slug"):
            AgentRegistry(chats=(*CHAT_ASSIGNMENTS, CHAT_ASSIGNMENTS[0]))


if __name__ == "__main__":
    unittest.main()
