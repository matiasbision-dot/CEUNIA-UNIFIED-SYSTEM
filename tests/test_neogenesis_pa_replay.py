import unittest

from experiments.neogenesis_pa_replay import build_replay


class NeogenesisReplayTests(unittest.TestCase):
    def test_replay_checks_pass(self):
        report = build_replay()
        self.assertTrue(report["checks_passed"])
        self.assertTrue(report["hash_chain_valid"])
        self.assertTrue(report["all_checkpoints_reference_prior_state"])
        self.assertTrue(report["negative_evidence_preserved"])

    def test_event_and_checkpoint_counts(self):
        report = build_replay()
        self.assertEqual(report["event_count"], 12)
        self.assertEqual(report["punto_albedrio_checkpoints"], 4)

    def test_all_four_pa_decisions_are_exercised(self):
        report = build_replay()
        self.assertEqual(
            report["decision_distribution"],
            {"continue": 1, "stop": 1, "transform": 1, "wait": 1},
        )

    def test_replay_is_deterministic(self):
        first = build_replay()
        second = build_replay()
        self.assertEqual(first["jsonl_sha256"], second["jsonl_sha256"])
        self.assertEqual(first["report_sha256"], second["report_sha256"])

    def test_scope_does_not_claim_real_world_efficacy(self):
        report = build_replay()
        self.assertEqual(report["scope"], "synthetic_software_behavior_only")
        self.assertTrue(any("Does not compare" in item for item in report["limitations"]))


if __name__ == "__main__":
    unittest.main()
