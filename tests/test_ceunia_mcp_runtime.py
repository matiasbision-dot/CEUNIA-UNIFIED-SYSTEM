import unittest

from ceunia_mcp.runtime import CEUNIAMCPRuntime


class CEUNIAMCPRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.runtime = CEUNIAMCPRuntime()

    def test_capabilities_fail_closed(self):
        capabilities = self.runtime.capabilities()
        self.assertFalse(capabilities["external_network_enabled"])
        self.assertFalse(capabilities["external_execution_enabled"])
        self.assertFalse(capabilities["raw_payload_retention"])
        self.assertEqual(capabilities["providers"], [])

    def test_observe_records_hash_not_raw_payload(self):
        result = self.runtime.observe({"topic": "synthetic", "score": 3})
        self.assertEqual(result["status"], "observed")
        self.assertEqual(len(result["payload_sha256"]), 64)
        self.assertFalse(result["raw_payload_retained"])
        event = self.runtime.audit_tail()["events"][0]
        self.assertNotIn("synthetic", str(event))
        self.assertNotIn('"score": 3', str(event))

    def test_meta_observe_is_metadata_only(self):
        result = self.runtime.meta_observe({"state": "test"})
        self.assertEqual(result["meta_observation"]["observation_level"], 2)
        self.assertIn("metadata_only", result["meta_observation"]["interpretation"])

    def test_opportunity_recommendation_never_authorizes_execution(self):
        result = self.runtime.evaluate_opportunity(
            opportunity_id="opp-test",
            title="Synthetic test",
            evidence_count=3,
            confidence=0.9,
            value=4,
            effort=2,
            risk=1,
            reversible=True,
        )
        self.assertEqual(result["action"], "act")
        self.assertFalse(result["execution_authorized"])
        self.assertIn("audit_event_sha256", result)

    def test_high_risk_opportunity_abstains(self):
        result = self.runtime.evaluate_opportunity(
            opportunity_id="opp-risk",
            title="High risk synthetic test",
            evidence_count=5,
            confidence=0.99,
            value=5,
            effort=1,
            risk=4.8,
            reversible=False,
        )
        self.assertEqual(result["action"], "abstain")
        self.assertFalse(result["execution_authorized"])

    def test_audit_chain_verifies_after_multiple_events(self):
        self.runtime.observe({"a": 1})
        self.runtime.meta_observe({"b": 2})
        self.runtime.evaluate_opportunity(
            opportunity_id="opp-1", title="Test", evidence_count=1,
            confidence=0.8, value=2, effort=2, risk=1,
        )
        result = self.runtime.verify_audit_chain()
        self.assertTrue(result["valid"])
        self.assertEqual(result["verified_events"], 3)

    def test_audit_tail_limit_is_bounded(self):
        with self.assertRaisesRegex(ValueError, "limit_must_be_integer"):
            self.runtime.audit_tail(limit=101)
        with self.assertRaises(ValueError):
            self.runtime.audit_tail(limit=True)

    def test_audit_capacity_fails_closed(self):
        runtime = CEUNIAMCPRuntime(max_events=1)
        runtime.observe({"a": 1})
        with self.assertRaisesRegex(RuntimeError, "audit_capacity_reached"):
            runtime.observe({"b": 2})

    def test_non_json_and_nan_payloads_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "payload_must_be_json_object"):
            self.runtime.observe({"bad": object()})
        with self.assertRaisesRegex(ValueError, "payload_must_be_json_object"):
            self.runtime.observe({"bad": float("nan")})


if __name__ == "__main__":
    unittest.main()
