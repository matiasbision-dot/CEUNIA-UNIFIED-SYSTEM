import unittest

from ceunia.guardian_access import evaluate_sensitive_release


class GuardianAccessTests(unittest.TestCase):
    def baseline(self, **changes):
        values = dict(
            classification="S2",
            identity_match=True,
            authenticated=True,
            session_fresh=True,
            authorized=True,
            consent_recorded=True,
            purpose_match=True,
            context_consistent=True,
            step_up_verified=True,
            independent_approval=False,
        )
        values.update(changes)
        return evaluate_sensitive_release(**values)

    def test_sensitive_release_allowed_only_with_verified_state(self):
        result = self.baseline()
        self.assertEqual(result["decision"], "ALLOW_WITHIN_VERIFIED_SCOPE")
        self.assertTrue(result["release_allowed"])
        self.assertFalse(result["data_released"])

    def test_identity_mismatch_blocks_and_requires_review(self):
        result = self.baseline(identity_match=False)
        self.assertEqual(result["decision"], "BLOCK_AND_REVIEW")
        self.assertFalse(result["release_allowed"])
        self.assertIn("IDENTITY_SESSION_MISMATCH", result["reason_codes"])

    def test_inconsistent_context_blocks(self):
        result = self.baseline(context_consistent=False)
        self.assertEqual(result["decision"], "BLOCK_AND_REVIEW")

    def test_missing_consent_holds_release(self):
        result = self.baseline(consent_recorded=False)
        self.assertEqual(result["decision"], "HOLD")
        self.assertFalse(result["release_allowed"])

    def test_stale_session_holds_release(self):
        result = self.baseline(session_fresh=False)
        self.assertIn("SESSION_STALE_OR_UNVERIFIED", result["reason_codes"])

    def test_s2_requires_step_up_authentication(self):
        result = self.baseline(step_up_verified=False)
        self.assertEqual(result["decision"], "HOLD")
        self.assertIn("STEP_UP_AUTHENTICATION_REQUIRED", result["reason_codes"])

    def test_s3_requires_independent_approval(self):
        result = self.baseline(classification="S3", independent_approval=False)
        self.assertEqual(result["decision"], "HOLD")
        self.assertIn("INDEPENDENT_APPROVAL_REQUIRED", result["reason_codes"])

    def test_invalid_classification_rejected(self):
        for classification in ("S4", [], None):
            with self.subTest(classification=classification):
                with self.assertRaises(ValueError):
                    self.baseline(classification=classification)

    def test_non_boolean_authorization_assertions_fail_closed(self):
        for field in ("identity_match", "authenticated", "session_fresh", "authorized",
                      "consent_recorded", "purpose_match", "context_consistent",
                      "step_up_verified", "independent_approval"):
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, "must be boolean"):
                    self.baseline(**{field: "true"})

    def test_no_mental_state_inference_or_automatic_release(self):
        result = self.baseline()
        self.assertFalse(result["user_state_inferred"])
        self.assertFalse(result["data_released"])



if __name__ == "__main__":
    unittest.main()
