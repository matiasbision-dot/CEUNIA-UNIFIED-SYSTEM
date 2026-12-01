import os,tempfile,unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from ceunia.omega14_federated_trust import FederationTrust,public_key_b64,verify_envelope

class Omega14Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.a=FederationTrust(os.path.join(self.tmp.name,"a.db"),"node-A")
  self.b=FederationTrust(os.path.join(self.tmp.name,"b.db"),"node-B")
  self.key=Ed25519PrivateKey.generate()
  self.bundle={"protocol":"CEUNIA_OMEGA13_FEDERATION_V1","source_id":"node-A",
    "events":[{"event_id":"e1","event_type":"DECISION","payload":{"action":"WAIT"}},
              {"event_id":"e2","event_type":"PRIVATE","payload":{"secret":"x"}}]}
 def tearDown(self):
  self.a.close();self.b.close();self.tmp.cleanup()
 def test_sign_and_verify_with_pinned_key(self):
  self.a.grant_consent("c1","node-B",["DECISION"])
  env=self.a.sign_bundle(self.bundle,"node-B",self.key)
  trust={"node-A":public_key_b64(self.key)}
  self.assertTrue(self.b.verify_incoming(env,trust)["valid"])
  self.assertEqual(len(env["bundle"]["events"]),1)
 def test_tampering_invalidates_signature(self):
  self.a.grant_consent("c1","node-B",["DECISION"])
  env=self.a.sign_bundle(self.bundle,"node-B",self.key)
  env["bundle"]["events"][0]["payload"]["action"]="DELETE"
  self.assertEqual(verify_envelope(env,{"node-A":public_key_b64(self.key)})["reason"],"signature_invalid")
 def test_key_pin_mismatch(self):
  self.a.grant_consent("c1","node-B",["DECISION"])
  env=self.a.sign_bundle(self.bundle,"node-B",self.key)
  other=Ed25519PrivateKey.generate()
  self.assertEqual(verify_envelope(env,{"node-A":public_key_b64(other)})["reason"],"public_key_pin_mismatch")
 def test_revoked_signer_rejected(self):
  self.a.grant_consent("c1","node-B",["DECISION"])
  env=self.a.sign_bundle(self.bundle,"node-B",self.key)
  self.assertEqual(verify_envelope(env,{"node-A":public_key_b64(self.key)},{"node-A"})["reason"],"signer_revoked")
 def test_recipient_mismatch(self):
  self.a.grant_consent("c1","node-C",["DECISION"])
  env=self.a.sign_bundle(self.bundle,"node-C",self.key)
  self.assertEqual(self.b.verify_incoming(env,{"node-A":public_key_b64(self.key)})["reason"],"recipient_mismatch")
 def test_consent_revocation_stops_future_sharing(self):
  self.a.grant_consent("c1","node-B",["DECISION"])
  self.a.revoke_consent("c1")
  env=self.a.sign_bundle(self.bundle,"node-B",self.key)
  self.assertEqual(env["bundle"]["events"],[])
 def test_unconsented_event_type_excluded(self):
  self.a.grant_consent("c1","node-B",["DECISION"])
  env=self.a.sign_bundle(self.bundle,"node-B",self.key)
  self.assertEqual([e["event_type"] for e in env["bundle"]["events"]],["DECISION"])
 def test_only_owner_can_sign(self):
  with self.assertRaises(PermissionError): self.a.sign_bundle(self.bundle,"node-B",self.key,role="viewer")
 def test_invalid_private_key_type(self):
  self.a.grant_consent("c1","node-B",["DECISION"])
  with self.assertRaises(TypeError): self.a.sign_bundle(self.bundle,"node-B",object())
if __name__=="__main__":unittest.main()
