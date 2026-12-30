import unittest

from ceunia.self_observation import (
    ClaimType, ProgressClaim, ProgressEvidence, VerificationStatus,
    audit_progress_claim, audit_progress_claims,
)


def claim(**overrides):
    values = dict(
        claim_id="claim-1", cycle_id="cycle-1", claim_type=ClaimType.INTENTION,
        statement="Implement self-observation", actor="system",
        timestamp="2026-12-30T00:00:00Z", system_version="test",
    )
    values.update(overrides)
    return ProgressClaim(**values)


class SelfObservationTests(unittest.TestCase):
    def test_intention_is_not_promoted_to_action(self):
        report = audit_progress_claim(claim())
        self.assertEqual(report.structural_status, "STRUCTURALLY_CONSISTENT")
        self.assertEqual(report.declared_type, "INTENTION")
        self.assertEqual(report.verification_status, "UNVERIFIED")

    def test_action_without_reference_and_evidence_is_gap(self):
        report = audit_progress_claim(claim(claim_type=ClaimType.ACTION))
        self.assertEqual(report.structural_status, "STRUCTURAL_GAP")
        self.assertIn("action_reference_missing", report.findings)
        self.assertIn("action_evidence_missing", report.findings)

    def test_result_requires_origin_observation_and_evidence(self):
        report = audit_progress_claim(claim(
            claim_type=ClaimType.RESULT, action_reference="action:1",
            observed_result="tests passed",
        ))
        self.assertEqual(report.structural_status, "STRUCTURAL_GAP")
        self.assertIn("result_evidence_missing", report.findings)

    def test_evidence_backed_action_is_only_structurally_consistent(self):
        evidence = ProgressEvidence(
            evidence_id="ev-1", evidence_type="workflow",
            reference="https://example.invalid/run/1",
            provenance="github-actions", description="CI run record",
        )
        report = audit_progress_claim(claim(
            claim_type=ClaimType.ACTION, action_reference="operation:1",
            evidence=(evidence,),
        ))
        self.assertEqual(report.structural_status, "STRUCTURALLY_CONSISTENT")
        self.assertEqual(report.verification_status, "UNVERIFIED")

    def test_verified_claim_without_evidence_is_flagged(self):
        report = audit_progress_claim(claim(
            verification_status=VerificationStatus.INTERNALLY_VERIFIED,
        ))
        self.assertIn("verification_status_exceeds_available_evidence", report.findings)

    def test_duplicate_claim_ids_rejected(self):
        with self.assertRaisesRegex(ValueError, "claim_ids_must_be_unique"):
            audit_progress_claims((claim(), claim()))

    def test_audit_hash_is_deterministic(self):
        self.assertEqual(audit_progress_claim(claim()).audit_hash,
                         audit_progress_claim(claim()).audit_hash)


if __name__ == "__main__":
    unittest.main()
