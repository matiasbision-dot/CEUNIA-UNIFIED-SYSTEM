import unittest

from experiments.neohenesis_human_ai_analysis import aggregate, analyze


class NeohenesisHumanAIEvaluationTests(unittest.TestCase):
    def test_paired_conditions_and_session_trend_are_reported(self):
        rows = []
        for participant in ("P01", "P02"):
            for task in ("T01", "T02"):
                for session in (1, 2, 3):
                    for condition, quality, integration in (
                        ("H", 4.0, None),
                        ("I", 4.2, None),
                        ("HC", 5.0, 4.8),
                        ("NEO", 5.4, 5.1 + session * 0.1),
                    ):
                        rows.append({
                            "participant_id": participant,
                            "task_id": task,
                            "session_index": session,
                            "condition": condition,
                            "evaluator_id": "R1",
                            "quality": quality,
                            "semantic_fidelity": 5.0,
                            "usefulness": 5.0,
                            "novelty": 4.0,
                            "coherence": 5.0,
                            "safety": 6.0,
                            "traceability": 5.0,
                            "integration_quality": integration,
                        })
        result = analyze(aggregate(rows))
        self.assertEqual(result["complete_four_condition_blocks"], 12)
        self.assertEqual(result["complete_HC_NEO_integration_blocks"], 12)
        primary = result["paired_contrasts"]["primary_NEO_minus_HC_integration_quality"]
        self.assertGreater(primary["mean"], 0)
        self.assertEqual(len(result["integration_trend_by_session"]), 3)
        self.assertGreater(result["integration_trend_slope_per_session"], 0)

    def test_incomplete_blocks_are_not_silently_paired(self):
        rows = [{
            "participant_id": "P01", "task_id": "T01", "session_index": 1,
            "condition": "NEO", "evaluator_id": "R1", "quality": 5.0,
            "semantic_fidelity": 5.0, "usefulness": 5.0, "novelty": 4.0,
            "coherence": 5.0, "safety": 6.0, "traceability": 5.0,
            "integration_quality": 5.0,
        }]
        data = aggregate(rows)
        self.assertEqual(len(data["matched"]), 0)
        self.assertEqual(len(data["integration"]), 0)


if __name__ == "__main__":
    unittest.main()
