import unittest
from ceunia.contextual_potentiator import CandidateEvidence, Recommendation, SelectorPolicy, select_configuration

class ContextualPotentiatorTests(unittest.TestCase):
 def setUp(self): self.policy=SelectorPolicy(min_samples=100,min_relative_gain=.02,max_incremental_cost=.2,max_risk=.25,max_inertia=.7)
 def test_selects_eligible_same_context_candidate(self):
  items=[CandidateEvidence("adaptive","delayed",500,.5,.46,.1,.1,.2,("run:adaptive-01",)),CandidateEvidence("other","smooth",500,.5,.3)]
  result=select_configuration(items,context="delayed",policy=self.policy)
  self.assertEqual(result.recommendation,Recommendation.POTENTIATE); self.assertEqual(result.candidate_name,"adaptive"); self.assertAlmostEqual(result.relative_gain,.08)
  self.assertEqual(result.authorization_status,"not_granted"); self.assertEqual(result.execution_status,"not_executed")
 def test_keeps_baseline_when_guardrail_fails(self):
  item=CandidateEvidence("heavy","smooth",500,.5,.4,.3,.1,.2)
  self.assertEqual(select_configuration([item],context="smooth",policy=self.policy).recommendation,Recommendation.KEEP_BASELINE)
 def test_keeps_baseline_when_sample_floor_not_met(self):
  item=CandidateEvidence("early","abrupt",20,.5,.3)
  self.assertEqual(select_configuration([item],context="abrupt",policy=self.policy).recommendation,Recommendation.KEEP_BASELINE)
 def test_waits_without_context_evidence(self):
  self.assertEqual(select_configuration([],context="unknown",policy=self.policy).recommendation,Recommendation.WAIT_FOR_EVIDENCE)
 def test_zero_baseline_loss_is_not_divided(self):
  item=CandidateEvidence("candidate","zero",500,0,0)
  self.assertEqual(select_configuration([item],context="zero",policy=self.policy).recommendation,Recommendation.KEEP_BASELINE)
 def test_rejects_invalid_risk(self):
  with self.assertRaisesRegex(ValueError,"risk_must_be_between"): CandidateEvidence("bad","x",10,.5,.4,risk=1.2)

if __name__=="__main__": unittest.main()
