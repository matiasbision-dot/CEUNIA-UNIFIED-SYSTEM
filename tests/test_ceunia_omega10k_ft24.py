import unittest
from experiments.ceunia_omega10k_ft24 import MAX_LOGICAL_AGENTS, build_schedule, fibonacci_tesla_terms

class Omega10KFT24Tests(unittest.TestCase):
    def test_series_starts_with_expected_terms_and_recurs(self):
        terms = fibonacci_tesla_terms(8)
        self.assertEqual(terms, [3, 6, 9, 15, 24, 39, 63, 102])
        for index in range(2, len(terms)):
            self.assertEqual(terms[index], terms[index - 1] + terms[index - 2])

    def test_requires_exactly_24_iterations(self):
        with self.assertRaises(ValueError):
            build_schedule(8)

    def test_schedule_has_24_rounds_and_capacity_cap(self):
        run = build_schedule()
        self.assertEqual(len(run["events"]), 24)
        self.assertEqual(run["logical_agent_capacity"], MAX_LOGICAL_AGENTS)
        self.assertEqual(run["events"][0]["active_logical_agents"], 300)
        self.assertEqual(run["events"][6]["active_logical_agents"], 6300)
        self.assertEqual(run["events"][7]["active_logical_agents"], 10000)
        self.assertTrue(all(e["active_logical_agents"] <= 10000 for e in run["events"]))

    def test_perspective_counts_sum_to_active_agents(self):
        for event in build_schedule()["events"]:
            self.assertEqual(sum(event["perspective_counts"].values()), event["active_logical_agents"])

    def test_pa_checkpoints_are_advisory_only(self):
        checkpoints = [e for e in build_schedule()["events"] if e["pa_checkpoint"]["required"]]
        self.assertEqual([e["iteration"] for e in checkpoints], [8, 16, 24])
        for event in checkpoints:
            self.assertFalse(event["pa_checkpoint"]["may_grant_permissions"])
            self.assertFalse(event["pa_checkpoint"]["may_execute_external_actions"])

    def test_no_real_agents_or_external_actions_are_claimed(self):
        run = build_schedule()
        self.assertEqual(run["real_ai_agents_connected"], 0)
        self.assertEqual(run["provider_calls"], 0)
        self.assertEqual(run["external_actions"], 0)
        self.assertEqual(run["execution_status"], "SIMULATION_ONLY")

    def test_hash_chain_is_deterministic_and_linked(self):
        first, second = build_schedule(), build_schedule()
        self.assertEqual(first["ledger_sha256"], second["ledger_sha256"])
        events = first["events"]
        self.assertEqual(events[0]["previous_event_sha256"], "0" * 64)
        for previous, current in zip(events, events[1:]):
            self.assertEqual(current["previous_event_sha256"], previous["event_sha256"])

if __name__ == "__main__":
    unittest.main()