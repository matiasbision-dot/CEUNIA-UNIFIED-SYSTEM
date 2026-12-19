import unittest
from ceunia.omega15_adaptive_governance import GovernanceContext,evaluate,batch_evaluate

def ctx(**overrides):
 d=dict(event_id="evt-1",source_id="node-A",signature_verified=True,
 consent_valid=True,event_type_allowed=True,evidence_complete=True,
 uncertainty=0.1,risk_level="LOW",reversible=True,human_review_required=False)
 d.update(overrides);return GovernanceContext(**d)

class Omega15Tests(unittest.TestCase):
 def test_low_risk_valid_event_eligible_not_executed(self):
  r=evaluate(ctx())
  self.assertEqual(r["status"],"ELIGIBLE_FOR_SEPARATE_AUTHORIZATION")
  self.assertFalse(r["execution_authorized"])
 def test_invalid_signature_quarantined(self):
  self.assertEqual(evaluate(ctx(signature_verified=False))["status"],"QUARANTINE_REQUIRES_REVIEW")
 def test_revoked_consent_quarantined(self):
  self.assertIn("CONSENT_MISSING_OR_REVOKED",evaluate(ctx(consent_valid=False))["reasons"])
 def test_out_of_scope_event_quarantined(self):
  self.assertIn("EVENT_TYPE_OUT_OF_SCOPE",evaluate(ctx(event_type_allowed=False))["reasons"])
 def test_missing_evidence_quarantined(self):
  self.assertIn("EVIDENCE_INCOMPLETE",evaluate(ctx(evidence_complete=False))["reasons"])
 def test_high_risk_quarantined(self):
  self.assertEqual(evaluate(ctx(risk_level="HIGH"))["status"],"QUARANTINE_REQUIRES_REVIEW")
 def test_unknown_risk_quarantined(self):
  self.assertEqual(evaluate(ctx(risk_level="UNKNOWN"))["status"],"QUARANTINE_REQUIRES_REVIEW")
 def test_uncertainty_threshold(self):
  self.assertEqual(evaluate(ctx(uncertainty=0.5))["status"],"QUARANTINE_REQUIRES_REVIEW")
 def test_moderate_risk_requires_human_review(self):
  self.assertEqual(evaluate(ctx(risk_level="MODERATE"))["status"],"HUMAN_REVIEW_RECOMMENDED")
 def test_non_reversible_quarantined(self):
  self.assertIn("ACTION_NOT_REVERSIBLE",evaluate(ctx(reversible=False))["reasons"])
 def test_explicit_review_flag_quarantined(self):
  self.assertIn("HUMAN_REVIEW_REQUIRED",evaluate(ctx(human_review_required=True))["reasons"])
 def test_invalid_uncertainty_rejected(self):
  with self.assertRaises(ValueError): evaluate(ctx(uncertainty=1.2))
 def test_batch_never_authorizes_execution(self):
  r=batch_evaluate([ctx(),ctx(event_id="evt-2",risk_level="CRITICAL")])
  self.assertFalse(r["batch_execution_authorized"])
  self.assertEqual(len(r["evaluations"]),2)
 def test_strict_types_and_finite_uncertainty(self):
  with self.assertRaises(ValueError): evaluate(ctx(consent_valid="yes"))
  with self.assertRaises(ValueError): evaluate(ctx(uncertainty=float("nan")))
  with self.assertRaises(ValueError): evaluate(ctx(event_id=7))
 def test_duplicate_batch_event_ids_rejected(self):
  with self.assertRaisesRegex(ValueError, "duplicate_event_id"):
   batch_evaluate([ctx(),ctx()])
 def test_no_policy_or_autonomy_mutation(self):
  r=evaluate(ctx())
  self.assertFalse(r["permission_changed"]);self.assertFalse(r["autonomy_changed"])
  self.assertFalse(r["model_updated"])
if __name__=="__main__":unittest.main()
