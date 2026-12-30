import os, tempfile, unittest\nfrom concurrent.futures import ThreadPoolExecutor
from ceunia.omega12_verifiable_memory import VerifiableMemory

class Omega12Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.path=os.path.join(self.tmp.name,"memory.sqlite3")
  self.mem=VerifiableMemory(self.path)
 def tearDown(self):
  self.mem.close(); self.tmp.cleanup()

 def test_concurrent_connections_append_a_single_valid_chain(self):
  def append_from_independent_connection(index):
   connection=VerifiableMemory(self.path)
   try:
    return connection.append(f"parallel-{index}","PARALLEL_TEST",{"index":index})
   finally:
    connection.close()
  with ThreadPoolExecutor(max_workers=8) as pool:
   results=list(pool.map(append_from_independent_connection, range(24)))
  self.assertEqual(len(results),24)
  verification=self.mem.verify()
  self.assertTrue(verification["valid"], verification)
  self.assertEqual(verification["events_checked"],24)
\n def test_append_and_verify(self):
  self.mem.append("e1","DECISION",{"action":"WAIT","confidence":0.4})
  self.assertTrue(self.mem.verify()["valid"])
 def test_persistence_after_reopen(self):
  self.mem.append("e1","DECISION",{"x":1}); self.mem.close()
  self.mem=VerifiableMemory(self.path)
  self.assertEqual(self.mem.read("e1")["payload"],{"x":1})
 def test_duplicate_rejected(self):
  self.mem.append("e1","DECISION",{})
  with self.assertRaisesRegex(ValueError,"unique"): self.mem.append("e1","DECISION",{})
 def test_payload_tampering_detected(self):
  self.mem.append("e1","DECISION",{"x":1})
  with self.mem.db: self.mem.db.execute("UPDATE payloads SET payload_json=? WHERE event_id='e1'",('{"x":2}',))
  self.assertEqual(self.mem.verify()["reason"],"payload_hash_mismatch")
 def test_redaction_retains_verifiable_hash_metadata(self):
  self.mem.append("e1","DECISION",{"private":"value"})
  self.mem.redact("e1","retention request")
  self.assertIsNone(self.mem.read("e1")["payload"])
  self.assertTrue(self.mem.verify()["valid"])
 def test_unexplained_missing_payload_detected(self):
  self.mem.append("e1","DECISION",{"x":1})
  with self.mem.db: self.mem.db.execute("DELETE FROM payloads WHERE event_id='e1'")
  self.assertEqual(self.mem.verify()["reason"],"payload_missing_without_redaction")
 def test_chain_links_multiple_events(self):
  self.mem.append("e1","DECISION",{"x":1}); self.mem.append("e2","REVIEW",{"y":2})
  self.assertTrue(self.mem.verify()["valid"])
  self.assertEqual(self.mem.verify()["events_checked"],2)
 def test_nonfinite_payload_rejected(self):
  with self.assertRaises(ValueError): self.mem.append("nan","DECISION",{"value":float("nan")})
  with self.assertRaises(ValueError): self.mem.append("inf","DECISION",{"value":float("inf")})
 def test_read_and_redact_require_string_event_ids(self):
  with self.assertRaisesRegex(ValueError,"event_id_required"): self.mem.read(7)
  with self.assertRaisesRegex(ValueError,"event_id_required"): self.mem.redact([], "reason")
 def test_invalid_payload_rejected(self):
  with self.assertRaisesRegex(ValueError,"object"): self.mem.append("e1","DECISION",[])
if __name__=="__main__": unittest.main()
