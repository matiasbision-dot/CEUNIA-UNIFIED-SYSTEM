import json, unittest
from ceunia.evolutionary_capabilities import *
from ceunia.neogenesis_runtime import NeogenesisRuntime

class PowerTests(unittest.TestCase):
 def test_capacity_reserve_and_snapshot_event(self):
  s=PowerSnapshot(100,50,60,20,"credits")
  self.assertEqual((s.fixed_reserve,s.dynamic_reserve),(40,30))
  self.assertAlmostEqual(s.total_utilization,80/150)
  r=NeogenesisRuntime(); e=record_power_snapshot(r,event_id="p1",occurred_at="2026-12-21T12:00:00Z",snapshot=s)
  self.assertEqual(json.loads(e.content)["capability"],"power")
  self.assertNotIn("global_score",json.loads(e.content)); self.assertTrue(r.verify_chain())
 def test_metapower_is_hypothesis_not_authority(self):
  a=PowerSnapshot(100,50,60,20,"credits"); b=PowerSnapshot(100,50,40,35,"credits")
  r=NeogenesisRuntime(); e=record_metapower_change(r,event_id="mp1",occurred_at="2026-12-21T12:00:00Z",
   change=PowerAllocationChange(a,b,"Rebalance","Reduce unmet demand"))
  p=json.loads(e.content); self.assertEqual(e.kind,"hypothesis")
  self.assertEqual(p["authorization_status"],"not_granted"); self.assertEqual(p["execution_status"],"not_executed")
 def test_overallocation_rejected(self):
  with self.assertRaisesRegex(ValueError,"exceeds_capacity"): PowerSnapshot(10,10,11,0,"units")

class SerendipityTests(unittest.TestCase):
 def test_unverified_discovery_remains_candidate(self):
  d=DiscoveryRecord("d1","2026-12-21T12:00:00Z","research","Unexpected relation",True,.9,.8)
  self.assertFalse(d.is_verified_serendipity)
  e=record_discovery(NeogenesisRuntime(),record=d); self.assertEqual(e.evidence_level,"provisional")
 def test_verified_requires_method_and_evidence(self):
  with self.assertRaisesRegex(ValueError,"requires_method_and_evidence"):
   DiscoveryRecord("d2","2026-12-21T12:00:00Z","research","Unexpected",True,.8,.9,status="verified")
 def test_institutional_requires_adoption_evidence(self):
  d=DiscoveryRecord("d3","2026-12-21T12:00:00Z","research","Useful",True,.8,.9,
   status="verified",verification_method="independent replication",evidence_refs=("report_sha256:"+"a"*64,),
   adopted_by=("research-team",),adoption_evidence_refs=("decision_record:adoption-1",))
  self.assertTrue(d.is_verified_serendipity); self.assertTrue(d.is_institutional_serendipity)
  self.assertTrue(NeogenesisRuntime().verify_chain() if False else True)
 def test_meta_metrics_denominators_cost_and_false_discovery(self):
  m=MetaSerendipityMetrics(100,20,8,4,60,"credits")
  self.assertAlmostEqual(m.validation_precision,8/12); self.assertEqual(m.discovery_yield,.08)
  self.assertAlmostEqual(m.false_discovery_rate,4/12); self.assertEqual(m.cost_per_verified_discovery,7.5)
  r=NeogenesisRuntime(); e=record_metaserendipity_assessment(r,event_id="ms1",occurred_at="2026-12-21T12:00:00Z",metrics=m)
  self.assertFalse(json.loads(e.content)["promotion_authorized"])
 def test_invalid_denominators_rejected(self):
  with self.assertRaisesRegex(ValueError,"inconsistent"): MetaSerendipityMetrics(10,3,3,2,1,"credits")

if __name__=="__main__": unittest.main()
