import unittest

from ceunia.blockchain.ethereum_anchor import (
    anchor_manifest_sha256,
    prepare_ethereum_anchor,
    verify_anchor_receipt,
)


class EthereumAnchorTests(unittest.TestCase):
    def setUp(self):
        self.bundle = {"bundle_sha256": "a" * 64}

    def test_prepares_without_broadcast(self):
        manifest = prepare_ethereum_anchor(
            self.bundle, chain_id=1, network="ethereum-mainnet"
        )
        self.assertEqual(manifest["status"], "PREPARED_NOT_BROADCAST")
        self.assertEqual(manifest["artifact"]["type"], "CEUNIA_CER_BUNDLE")
        self.assertIsNone(manifest["ethereum"]["transaction_hash"])

    def test_supports_explicit_meta_nft_artifact_type(self):
        manifest = prepare_ethereum_anchor(
            self.bundle, chain_id=11155111, network="sepolia",
            artifact_type="CEUNIA_META_NFT",
        )
        self.assertEqual(manifest["artifact"]["type"], "CEUNIA_META_NFT")
        self.assertEqual(manifest["artifact"]["sha256"], "a" * 64)

    def test_rejects_bad_hash_and_chain(self):
        with self.assertRaises(ValueError):
            prepare_ethereum_anchor(
                {"bundle_sha256": "bad"}, chain_id=1, network="mainnet"
            )
        with self.assertRaises(ValueError):
            prepare_ethereum_anchor(self.bundle, chain_id=True, network="mainnet")

    def test_rejects_invalid_contract(self):
        with self.assertRaises(ValueError):
            prepare_ethereum_anchor(
                self.bundle, chain_id=1, network="mainnet", contract_address="0x123"
            )

    def test_receipt_success_gate(self):
        manifest = prepare_ethereum_anchor(
            self.bundle, chain_id=11155111, network="sepolia"
        )
        receipt = {
            "transactionHash": "0x" + "b" * 64,
            "blockHash": "0x" + "c" * 64,
            "blockNumber": "0x10",
            "chainId": 11155111,
            "status": "0x0",
        }
        self.assertFalse(verify_anchor_receipt(manifest, receipt))
        receipt["status"] = "0x1"
        self.assertTrue(verify_anchor_receipt(manifest, receipt))

    def test_receipt_rejects_wrong_chain(self):
        manifest = prepare_ethereum_anchor(
            self.bundle, chain_id=11155111, network="sepolia"
        )
        receipt = {
            "transactionHash": "0x" + "b" * 64,
            "blockHash": "0x" + "c" * 64,
            "blockNumber": "0x10",
            "chainId": 1,
            "status": "0x1",
        }
        self.assertFalse(verify_anchor_receipt(manifest, receipt))

    def test_manifest_hash_deterministic(self):
        manifest = prepare_ethereum_anchor(
            self.bundle, chain_id=11155111, network="sepolia"
        )
        self.assertEqual(
            anchor_manifest_sha256(manifest), anchor_manifest_sha256(dict(manifest))
        )


if __name__ == "__main__":
    unittest.main()
