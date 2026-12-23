import unittest
from ceunia.territorial_scenario import run_scenario

class TerritorialScenarioTests(unittest.TestCase):
    def test_twenty_agents_two_communities_three_territories(self):
        result = run_scenario()
        self.assertEqual((result.agents, result.communities, result.territories), (20,2,3))
        self.assertEqual(result.proposals, 100)
    def test_reproducible(self):
        self.assertEqual(run_scenario(seed=7), run_scenario(seed=7))
    def test_decision_counts_sum_to_proposals(self):
        result = run_scenario(proposal_count=60)
        self.assertEqual(sum(result.baseline.values()), 60)
        self.assertEqual(sum(result.punto_albedrio.values()), 60)
    def test_invalid_proposal_count(self):
        with self.assertRaises(ValueError):
            run_scenario(proposal_count=0)

if __name__ == "__main__":
    unittest.main()
