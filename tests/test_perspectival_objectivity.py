import unittest
from core.perspectival_objectivity import PerspectiveRecord, assess_perspective

class PerspectiveAssessmentTests(unittest.TestCase):
    def complete_record(self):
        return PerspectiveRecord(
            perspective_id="p-001",
            standpoint="A bounded system perspective shaped by context",
            claims=("Claim A",),
            evidence_refs=("dataset:sample-01",),
            uncertainty_note="Evidence is limited to the sampled context.",
            counterperspectives=("Alternative interpretation B",),
            method_note="Claims compared against cited observations.",
            revision_conditions=("Revise if independent replication contradicts claim A",),
        )

    def test_complete_record_is_eligible_for_review(self):
        result = assess_perspective(self.complete_record())
        self.assertTrue(result.eligible_for_shared_review)
        self.assertEqual(result.score, 1.0)

    def test_missing_evidence_blocks_eligibility(self):
        record = self.complete_record()
        record = PerspectiveRecord(**{**record.__dict__, "evidence_refs": ()})
        result = assess_perspective(record)
        self.assertFalse(result.eligible_for_shared_review)
        self.assertFalse(result.checks["evidence_traceable"])

    def test_missing_counterview_reduces_score_but_is_not_hard_gate(self):
        record = self.complete_record()
        record = PerspectiveRecord(**{**record.__dict__, "counterperspectives": ()})
        result = assess_perspective(record)
        self.assertTrue(result.eligible_for_shared_review)
        self.assertLess(result.score, 1.0)

    def test_score_is_not_truth_claim(self):
        result = assess_perspective(self.complete_record())
        self.assertTrue(any("does not establish" in item for item in result.limitations))

if __name__ == "__main__":
    unittest.main()
