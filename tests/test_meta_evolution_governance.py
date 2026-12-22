import unittest
from ceunia.meta_evolution_governance import (
    meta_audit, LivingMemoryLedger, recommend_point_of_albedo,
    register_serendipity, validate_serendipity, compare_interia_proposals,
)

class MetaEvolutionGovernanceTests(unittest.TestCase):
    def test_audit_abstains_on_missing_ci_and_flags_missing_digest(self):
        findings=meta_audit(artifacts=[{"evidence_ref":"ev-1"}],ci_checks=[])
        self.assertEqual(findings[0].status,"FAIL")
        self.assertEqual(findings[1].status,"ABSTAIN")

    def test_living_memory_hash_chain_detects_tampering(self):
        ledger=LivingMemoryLedger()
        ledger.append(event_type="experiment",content={"mae":0.2},
                      evidence_refs=["artifact://1"],attribution="agent-A",
                      observed_at="2026-12-21T00:00:00Z")
        self.assertTrue(ledger.verify())
        ledger.records[0]["content"]["mae"]=0.9
        self.assertFalse(ledger.verify())

    def test_pa_is_consultative_and_requires_evidence_for_progress(self):
        waiting=recommend_point_of_albedo(trigger="drift",alternatives=["A","B"],
                                          evidence_refs=[],uncertainty="high")
        self.assertEqual(waiting.status,"WAIT_FOR_EVIDENCE")
        reviewed=recommend_point_of_albedo(trigger="drift",alternatives=["A","B"],
                                            evidence_refs=["ev-2"],uncertainty="high")
        self.assertEqual(reviewed.authorization_status,"NOT_GRANTED")
        self.assertEqual(reviewed.execution_status,"NOT_EXECUTED")

    def test_serendipity_requires_validation_before_value(self):
        discovery=register_serendipity(discovery_id="S-1",description="Unexpected pattern",
                                       evidence_refs=["ev-3"])
        self.assertEqual(discovery.status,"PENDING_VALIDATION")
        checked=validate_serendipity(discovery,validation_evidence=["replica-1"],
                                     result="SUPPORTED",institutional_value="adoption candidate")
        self.assertEqual(checked.status,"VALIDATED")
        self.assertEqual(checked.institutional_value,"adoption candidate")

    def test_interia_requires_evidence_and_attribution(self):
        result=compare_interia_proposals([{"agent_id":"A","result":"x"}])
        self.assertEqual(result["status"],"ABSTAIN")
        result=compare_interia_proposals([{
            "agent_id":"A","attribution":"agent-A","result":"x",
            "evidence_refs":["ev-4"],"independent_replications":2,"evidence_quality":0.8
        }])
        self.assertEqual(result["status"],"RECOMMEND_REVIEW")
        self.assertEqual(result["execution_status"],"NOT_EXECUTED")

if __name__=="__main__":
    unittest.main()
