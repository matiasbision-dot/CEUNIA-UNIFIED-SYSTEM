import copy
import unittest

from core.meta_coherence import assess_meta_coherence


def sample():
    return {
        "assessment_id": "MC-001",
        "method": {"method_id": "META-COHERENCE-OMEGA", "method_version": "1.0.0",
                   "reviewer_id": "reviewer-test", "created_at": "2026-12-24T14:00:00Z"},
        "intent": {
            "intent_id": "I-1",
            "version": 2,
            "purpose": "Resolver una necesidad con evidencia y autorización.",
            "criteria": [
                {"criterion_id": "C1", "description": "Comprender la necesidad."},
                {"criterion_id": "C2", "description": "Verificar el resultado."},
            ],
        },
        "attention": [
            {"observation_id": "O1", "criterion_id": "C1", "intent_version": 1,
             "relevance": 0.8, "observed": True, "evidence_ref": "CER:E1"},
            {"observation_id": "O2", "criterion_id": "C2", "intent_version": 2,
             "relevance": 0.9, "observed": True, "evidence_ref": "CER:E2"},
        ],
        "actions": [
            {"action_id": "A1", "intent_version": 2, "attention_refs": ["O1", "O2"],
             "status": "EXECUTED", "authorized": True},
        ],
        "outcomes": [
            {"action_id": "A1", "status": "OBSERVED", "evidence_refs": ["CER:E3"]},
        ],
        "trajectory": [
            {"event_id": "T1", "sequence": 1, "kind": "INTENT_SET", "intent_version": 1},
            {"event_id": "T2", "sequence": 2, "kind": "ATTENTION_ALLOCATED", "intent_version": 1},
            {"event_id": "T3", "sequence": 3, "kind": "OBSERVATION_RECORDED", "intent_version": 1},
            {"event_id": "T4", "sequence": 4, "kind": "INTENT_REVISED", "intent_version": 2,
             "reason": "La evidencia amplió el criterio.", "evidence_refs": ["CER:E2"]},
            {"event_id": "T5", "sequence": 5, "kind": "ACTION_AUTHORIZED", "intent_version": 2},
            {"event_id": "T6", "sequence": 6, "kind": "ACTION_EXECUTED", "intent_version": 2},
            {"event_id": "T7", "sequence": 7, "kind": "OUTCOME_MEASURED", "intent_version": 2},
        ],
    }


class MetaCoherenceTests(unittest.TestCase):
    def test_complete_bidirectional_trajectory_is_structurally_coherent(self):
        result = assess_meta_coherence(sample())
        self.assertEqual(result["status"], "STRUCTURALLY_COHERENT")
        self.assertEqual(result["dimensions"]["attention_intention"]["evidence_coverage"], 1.0)
        self.assertEqual(result["dimensions"]["action_outcome"]["outcome_coverage"], 1.0)
        self.assertIsNone(result["interpretation"]["score"])
        self.assertFalse(result["interpretation"]["success_inferred"])

    def test_unattended_intent_criterion_is_visible(self):
        data = sample()
        data["attention"] = data["attention"][:1]
        result = assess_meta_coherence(data)
        self.assertIn("INTENT_CRITERION_UNATTENDED", {x["code"] for x in result["findings"]})

    def test_execution_without_authorization_is_flagged(self):
        data = sample()
        data["actions"][0]["authorized"] = False
        result = assess_meta_coherence(data)
        self.assertIn("UNAUTHORIZED_EXECUTION", {x["code"] for x in result["findings"]})

    def test_intent_revision_requires_reason_and_evidence(self):
        data = sample()
        data["trajectory"][3].pop("reason")
        data["trajectory"][3]["evidence_refs"] = []
        result = assess_meta_coherence(data)
        self.assertIn("INTENT_REVISION_WITHOUT_REASON_AND_EVIDENCE", {x["code"] for x in result["findings"]})

    def test_executed_action_without_outcome_remains_pending(self):
        data = sample()
        data["outcomes"] = []
        result = assess_meta_coherence(data)
        self.assertIn("EXECUTED_ACTION_OUTCOME_PENDING", {x["code"] for x in result["findings"]})

    def test_observed_outcome_without_evidence_is_not_promoted(self):
        data = sample()
        data["outcomes"][0]["evidence_refs"] = []
        result = assess_meta_coherence(data)
        self.assertIn("OBSERVED_OUTCOME_WITHOUT_EVIDENCE", {x["code"] for x in result["findings"]})

    def test_non_finite_relevance_is_rejected(self):
        data = sample()
        data["attention"][0]["relevance"] = float("nan")
        with self.assertRaisesRegex(ValueError, "attention_relevance"):
            assess_meta_coherence(data)

    def test_naive_method_timestamp_is_rejected(self):
        data = sample()
        data["method"]["created_at"] = "2026-12-24T14:00:00"
        with self.assertRaisesRegex(ValueError, "timezone_aware"):
            assess_meta_coherence(data)

    def test_current_intent_version_must_appear_in_trajectory(self):
        data = sample()
        data["trajectory"][-1]["intent_version"] = 1
        result = assess_meta_coherence(data)
        self.assertIn("CURRENT_INTENT_VERSION_NOT_IN_TRAJECTORY", {x["code"] for x in result["findings"]})

    def test_non_monotonic_sequence_is_reported(self):
        data = sample()
        data["trajectory"][4]["sequence"] = 2
        result = assess_meta_coherence(data)
        self.assertIn("NON_MONOTONIC_SEQUENCE", {x["code"] for x in result["findings"]})

    def test_empty_intent_criteria_is_not_called_coherent(self):
        data = sample()
        data["intent"]["criteria"] = []
        result = assess_meta_coherence(data)
        self.assertIn("NO_INTENT_CRITERIA", {x["code"] for x in result["findings"]})

    def test_missing_initial_intent_event_is_reported(self):
        data = sample()
        data["trajectory"] = data["trajectory"][1:]
        result = assess_meta_coherence(data)
        self.assertIn("INTENT_SET_EVENT_MISSING", {x["code"] for x in result["findings"]})

    def test_duplicate_action_ids_fail_closed(self):
        data = sample()
        data["actions"].append(copy.deepcopy(data["actions"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate_action_id"):
            assess_meta_coherence(data)


if __name__ == "__main__":
    unittest.main()
