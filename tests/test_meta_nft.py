import unittest
from ceunia.blockchain.meta_nft import prepare_meta_nft, prepare_meta_nft_ethereum_anchor, verify_meta_nft_manifest

class MetaNFTTests(unittest.TestCase):
    def setUp(self):
        self.kwargs = {
            "asset_id": "ceunia-core-v9", "title": "CEUNIA Core v9",
            "asset_type": "architecture", "version": "9.0.0",
            "evidence_refs": [{"module":"CER","record_id":"cer-001","sha256":"a"*64,"evidence_state":"REPORTED"}],
            "contributors": [{"contributor_id":"contributor:founder","role":"originator","attribution_basis":"declared_contribution"}],
            "rights": {"rights_statement":"All rights reserved unless separately licensed.","license":None},
        }
    def test_prepares_without_minting(self):
        m = prepare_meta_nft(**self.kwargs)
        self.assertEqual(m["manifest_status"], "PREPARED_NOT_MINTED")
        self.assertEqual(m["tokenization_target"]["standard"], "ERC-721")
        self.assertIsNone(m["tokenization_target"]["token_id"])
        self.assertTrue(verify_meta_nft_manifest(m))
    def test_tampering_is_detected(self):
        m = prepare_meta_nft(**self.kwargs)
        m["title"] = "Changed"
        self.assertFalse(verify_meta_nft_manifest(m))
    def test_reuses_ethereum_anchor_module(self):
        m = prepare_meta_nft(**self.kwargs)
        a = prepare_meta_nft_ethereum_anchor(m)
        self.assertEqual(a["schema"], "ceunia.ethereum.anchor.v1")
        self.assertEqual(a["artifact"]["sha256"], m["meta_nft_sha256"])
        self.assertEqual(a["status"], "PREPARED_NOT_BROADCAST")
    def test_rejects_bad_evidence_hash(self):
        kw = dict(self.kwargs)
        kw["evidence_refs"] = [{"module":"CER","record_id":"bad","sha256":"no","evidence_state":"REPORTED"}]
        with self.assertRaises(ValueError): prepare_meta_nft(**kw)
    def test_rejects_unsupported_standard(self):
        kw = dict(self.kwargs); kw["token_standard"] = "ERC-20"
        with self.assertRaises(ValueError): prepare_meta_nft(**kw)

if __name__ == "__main__": unittest.main()
