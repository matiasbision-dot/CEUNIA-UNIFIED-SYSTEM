import unittest
from ceunia.omega10_metaevaluation import DecisionRecord, OutcomeReview, meta_evaluate

class Omega10Tests(unittest.TestCase):
 def setUp(self):
  self.d=DecisionRecord("d1","ABSTAIN","avoid unsupported confirmation",("e1",),.8,("CONFIRM","ESCALATE"),"Evidence insufficient",True)
  self.r=OutcomeReview("d1","SUPPORTED","reviewer-1",("e2",),"Abstention was appropriate given evidence")
 def test_records_review_without_score(self):
  result=meta_evaluate(self.d,self.r)
  self.assertEqual(result["assessment"]["status"],"HUMAN_ADJUDICATED")
  self.assertIsNone(result["assessment"]["decision_quality_score"])
 def test_no_autonomous_change(self):
  result=meta_evaluate(self.d,self.r)
  self.assertFalse(result["guardrails"]["model_updated"])
  self.assertFalse(result["guardrails"]["autonomy_changed"])
 def test_inconclusive_stays_inconclusive(self):
  r=OutcomeReview("d1","INCONCLUSIVE","reviewer-1",("e2",),"Insufficient follow-up")
  self.assertEqual(meta_evaluate(self.d,r)["assessment"]["status"],"INCONCLUSIVE")
 def test_mismatched_ids_rejected(self):
  r=OutcomeReview("other","SUPPORTED","reviewer-1",("e2",),"Reviewed")
  with self.assertRaisesRegex(ValueError,"mismatch"): meta_evaluate(self.d,r)
 def test_invalid_action_rejected(self):
  d=DecisionRecord("d1","GUESS","objective",(),None,(),"because",True)
  with self.assertRaisesRegex(ValueError,"invalid_action"): meta_evaluate(d,self.r)
 def test_nonfinite_uncertainty_and_malformed_fields_rejected(self):
  d=DecisionRecord("d2","WAIT","objective",["e1"],float("nan"),(),"because",True)
  with self.assertRaises(ValueError): d.validate()
  d=DecisionRecord("d2","WAIT","objective",(),None,(),"because","yes")
  with self.assertRaises(ValueError): d.validate()
  r=OutcomeReview("d1","SUPPORTED",7,(),"reviewed")
  with self.assertRaises(ValueError): r.validate()
 def test_human_gate_cannot_be_disabled(self):
  d=DecisionRecord("d1","WAIT","objective",(),None,(),"because",False)
  with self.assertRaisesRegex(ValueError,"cannot_be_disabled"): meta_evaluate(d,self.r)
if __name__=="__main__": unittest.main()
