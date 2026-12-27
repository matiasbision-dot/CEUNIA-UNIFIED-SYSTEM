import unittest
from datetime import datetime,timezone,timedelta
from ceunia.independent_evidence_gate import IndependentEvidenceGate,IndependentEvidencePolicy

class IndependentEvidenceGateTests(unittest.TestCase):
 def setUp(self): self.g=IndependentEvidenceGate(policy=IndependentEvidencePolicy(confirmations_required=2,minimum_interval_seconds=60))
 def signal(self,i,sec,positive=True):
  t=datetime(2026,12,1,tzinfo=timezone.utc)+timedelta(seconds=sec)
  return {"signal_id":i,"observed_at":t.isoformat(),"drift_detected":positive}
 def test_first_positive_waits(self):
  self.assertEqual(self.g.evaluate(self.signal("a",0))["state"],"PENDING_INDEPENDENT_CONFIRMATION")
 def test_too_close_positive_does_not_count(self):
  self.g.evaluate(self.signal("a",0))
  r=self.g.evaluate(self.signal("b",20))
  self.assertEqual(r["state"],"INSUFFICIENT_INDEPENDENT_TIME_SEPARATION")
  self.assertEqual(r["unique_positive_evidence_count"],1)
 def test_separated_unique_evidence_confirms(self):
  self.g.evaluate(self.signal("a",0))
  r=self.g.evaluate(self.signal("b",61))
  self.assertEqual(r["state"],"CONFIRMED_INDEPENDENT_EVIDENCE_REQUIRES_HUMAN_REVIEW")
  self.assertEqual(r["execution"],"NOT_EXECUTED")
 def test_negative_resets_sequence(self):
  self.g.evaluate(self.signal("a",0))
  r=self.g.evaluate(self.signal("b",30,False))
  self.assertEqual(r["unique_positive_evidence_count"],0)
 def test_duplicate_id_rejected(self):
  self.g.evaluate(self.signal("a",0))
  with self.assertRaisesRegex(ValueError,"duplicate"): self.g.evaluate(self.signal("a",61))
 def test_invalid_timezone_rejected(self):
  with self.assertRaisesRegex(ValueError,"timezone"): self.g.evaluate({"signal_id":"x","observed_at":"2026-12-01T00:00:00","drift_detected":True})

if __name__=="__main__": unittest.main()
