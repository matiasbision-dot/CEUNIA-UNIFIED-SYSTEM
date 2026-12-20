import os, tempfile, unittest
from ceunia.omega13_federated_memory import FederatedMemory

class Omega13Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.a=FederatedMemory(os.path.join(self.tmp.name,"a.db"),"node-A")
  self.b=FederatedMemory(os.path.join(self.tmp.name,"b.db"),"node-B")
 def tearDown(self):
  self.a.close(); self.b.close(); self.tmp.cleanup()
 def test_verified_roundtrip(self):
  self.a.append_local("d1","DECISION",{"action":"WAIT"})
  bundle=self.a.export_bundle()
  result=self.b.import_bundle(bundle)
  self.assertEqual(result["inserted"],1)
  self.assertTrue(self.b.verify_source("node-A")["valid"])
 def test_idempotent_import(self):
  self.a.append_local("d1","DECISION",{"x":1}); bundle=self.a.export_bundle()
  self.b.import_bundle(bundle); again=self.b.import_bundle(bundle)
  self.assertEqual(again["duplicates"],1)
  self.assertEqual(again["inserted"],0)
 def test_payload_tampering_rejected(self):
  self.a.append_local("d1","DECISION",{"x":1}); bundle=self.a.export_bundle()
  bundle["events"][0]["payload"]["x"]=2
  with self.assertRaisesRegex(ValueError,"payload_hash_mismatch"): self.b.import_bundle(bundle)
 def test_hash_tampering_rejected(self):
  self.a.append_local("d1","DECISION",{"x":1}); bundle=self.a.export_bundle()
  bundle["events"][0]["event_hash"]="0"*64
  with self.assertRaisesRegex(ValueError,"event_hash_mismatch"): self.b.import_bundle(bundle)
 def test_conflicting_sequence_rejected_atomically(self):
  self.a.append_local("d1","DECISION",{"x":1}); bundle=self.a.export_bundle()
  self.b.import_bundle(bundle)
  altered=dict(bundle); altered["events"]=[dict(bundle["events"][0],event_id="other")]
  with self.assertRaises(ValueError): self.b.import_bundle(altered)
  self.assertEqual(len(self.b.source_events("node-A")),1)
 def test_self_import_rejected(self):
  self.a.append_local("d1","DECISION",{"x":1})
  with self.assertRaisesRegex(ValueError,"self_import"): self.a.import_bundle(self.a.export_bundle())
 def test_role_gate(self):
  with self.assertRaises(PermissionError): self.a.export_bundle(role="viewer")
  with self.assertRaises(PermissionError): self.b.import_bundle({"x":1},role="viewer")
 def test_sources_remain_separate(self):
  self.a.append_local("a1","DECISION",{"x":1}); self.b.append_local("b1","DECISION",{"x":2})
  self.a.import_bundle(self.b.export_bundle())
  self.assertEqual(len(self.a.source_events("node-A")),1)
  self.assertEqual(len(self.a.source_events("node-B")),1)
 def test_nonfinite_payload_and_invalid_local_fields_rejected(self):
  with self.assertRaises(ValueError): self.a.append_local("bad","DECISION",{"x":float("nan")})
  with self.assertRaisesRegex(ValueError,"event_id_required"): self.a.append_local(7,"DECISION",{})
  with self.assertRaisesRegex(ValueError,"event_type_required"): self.a.append_local("e2","",{})
 def test_malformed_bundle_shape_rejected(self):
  self.assertFalse(self.b.verify_bundle([])["valid"])
  with self.assertRaisesRegex(ValueError,"bundle_verification_failed"): self.b.import_bundle([])
 def test_duplicate_event_ids_and_boolean_sequence_rejected(self):
  self.a.append_local("e1","DECISION",{"x":1})
  self.a.append_local("e2","DECISION",{"x":2})
  bundle=self.a.export_bundle()
  duplicate={"protocol":bundle["protocol"],"source_id":bundle["source_id"],"events":[dict(bundle["events"][0]),dict(bundle["events"][1])]}
  duplicate["events"][1]["event_id"]=duplicate["events"][0]["event_id"]
  self.assertEqual(self.b.verify_bundle(duplicate)["reason"],"duplicate_event_id")
  boolean_seq={"protocol":bundle["protocol"],"source_id":bundle["source_id"],"events":[dict(bundle["events"][0])]}
  boolean_seq["events"][0]["seq"]=True
  self.assertEqual(self.b.verify_bundle(boolean_seq)["reason"],"sequence_mismatch")
 def test_naive_timestamp_and_invalid_role_rejected(self):
  self.a.append_local("e1","DECISION",{"x":1})
  bundle=self.a.export_bundle()
  bundle["events"][0]["created_at"]="2026-12-01T10:00:00"
  self.assertEqual(self.b.verify_bundle(bundle)["reason"],"invalid_timestamp")
  with self.assertRaises(PermissionError): self.a.export_bundle(role=[])
 def test_local_chain_continues_after_import(self):
  self.a.append_local("a1","DECISION",{"x":1}); self.a.import_bundle(self.b.export_bundle())
  self.a.append_local("a2","REVIEW",{"y":2})
  self.assertTrue(self.a.verify_source("node-A")["valid"])
if __name__=="__main__": unittest.main()
