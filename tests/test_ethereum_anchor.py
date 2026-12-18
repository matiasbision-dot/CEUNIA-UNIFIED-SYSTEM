import unittest
from ceunia.blockchain.ethereum_anchor import prepare_ethereum_anchor, verify_anchor_receipt, anchor_manifest_sha256
class EthereumAnchorTests(unittest.TestCase):
 def setUp(self): self.bundle={"bundle_sha256":"a"*64}
 def test_prepares_without_broadcast(self):
  m=prepare_ethereum_anchor(self.bundle,chain_id=1,network="ethereum-mainnet")
  self.assertEqual(m["status"],"PREPARED_NOT_BROADCAST"); self.assertIsNone(m["ethereum"]["transaction_hash"])
 def test_rejects_bad_hash_and_chain(self):
  with self.assertRaises(ValueError): prepare_ethereum_anchor({"bundle_sha256":"bad"},chain_id=1,network="mainnet")
  with self.assertRaises(ValueError): prepare_ethereum_anchor(self.bundle,chain_id=True,network="mainnet")
 def test_rejects_invalid_contract(self):
  with self.assertRaises(ValueError): prepare_ethereum_anchor(self.bundle,chain_id=1,network="mainnet",contract_address="0x123")
 def test_receipt_success_gate(self):
  m=prepare_ethereum_anchor(self.bundle,chain_id=1,network="mainnet")
  r={"transactionHash":"0x"+"b"*64,"blockHash":"0x"+"c"*64,"blockNumber":"0x10","status":"0x0"}
  self.assertFalse(verify_anchor_receipt(m,r)); r["status"]="0x1"; self.assertTrue(verify_anchor_receipt(m,r))
 def test_manifest_hash_deterministic(self):
  m=prepare_ethereum_anchor(self.bundle,chain_id=11155111,network="sepolia")
  self.assertEqual(anchor_manifest_sha256(m),anchor_manifest_sha256(dict(m)))
if __name__=="__main__": unittest.main()