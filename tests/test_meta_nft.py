import unittest
from ceunia.blockchain.meta_nft import (prepare_meta_nft, prepare_meta_nft_ethereum_anchor, prepare_meta_nft_from_cer_bundle, prepare_meta_nft_from_omega12_manifest, prepare_meta_nft_from_omega13_bundle, sha256_json, verify_meta_nft_manifest)

from ceunia.omega13_federated_memory import canonical, digest, event_hash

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
        self.assertEqual(a["artifact"]["type"], "CEUNIA_META_NFT")
        self.assertEqual(a["status"], "PREPARED_NOT_BROADCAST")
    def test_cer_bundle_adapter_preserves_digest_and_state(self):
        m = prepare_meta_nft_from_cer_bundle(
            cer_bundle={"bundle_sha256": "b" * 64},
            cer_record_id="cer-bundle-7",
            evidence_state="REPORTED",
            asset_id="ceunia-experiment-7",
            title="Experiment 7",
            asset_type="experiment",
            version="1.0.0",
            contributors=self.kwargs["contributors"],
            rights=self.kwargs["rights"],
        )
        self.assertEqual(m["evidence_refs"][0]["module"], "CER/MetaCode")
        self.assertEqual(m["evidence_refs"][0]["sha256"], "b" * 64)
        self.assertEqual(m["evidence_refs"][0]["evidence_state"], "REPORTED")

    def test_omega12_manifest_adapter_recomputes_chain(self):
        payload_hash = "c" * 64
        created = "2026-12-22T12:00:00+00:00"
        event_digest = sha256_json({
            "event_id": "evt-omega12-1", "event_type": "decision",
            "created_at": created, "payload_hash": payload_hash,
            "previous_hash": "GENESIS",
        })
        manifest = {
            "format": "CEUNIA_OMEGA12_MANIFEST_V1",
            "verification": {"valid": True, "events_checked": 1, "last_hash": event_digest},
            "events": [{
                "event_id": "evt-omega12-1", "event_type": "decision",
                "created_at": created, "payload_hash": payload_hash,
                "previous_hash": "GENESIS", "event_hash": event_digest,
            }],
        }
        m = prepare_meta_nft_from_omega12_manifest(
            omega12_manifest=manifest, asset_id="omega12-asset",
            title="Ω12 event", asset_type="memory-evidence", version="1.0",
            contributors=self.kwargs["contributors"], rights=self.kwargs["rights"],
        )
        self.assertEqual(m["evidence_refs"][0]["module"], "Ω12")
        self.assertEqual(m["evidence_refs"][0]["sha256"], event_digest)

    def test_omega12_manifest_rejects_chain_tampering(self):
        manifest = {
            "format": "CEUNIA_OMEGA12_MANIFEST_V1",
            "verification": {"valid": True, "events_checked": 1, "last_hash": "d" * 64},
            "events": [{
                "event_id": "evt", "event_type": "decision",
                "created_at": "2026-12-22T12:00:00+00:00",
                "payload_hash": "c" * 64, "previous_hash": "GENESIS",
                "event_hash": "d" * 64,
            }],
        }
        with self.assertRaises(ValueError):
            prepare_meta_nft_from_omega12_manifest(
                omega12_manifest=manifest, asset_id="bad", title="Bad",
                asset_type="memory-evidence", version="1.0",
                contributors=self.kwargs["contributors"], rights=self.kwargs["rights"],
            )

    def test_omega13_bundle_adapter_verifies_source_chain(self):
        source = "instance-alpha"
        payload = {"decision": "hold", "confidence": 0.7}
        payload_hash = digest(canonical(payload))
        created = "2026-12-22T12:00:00+00:00"
        event_digest = event_hash(source, 1, "evt-omega13-1", "decision", created, payload_hash, "GENESIS")
        bundle = {
            "protocol": "CEUNIA_OMEGA13_FEDERATION_V1", "source_id": source,
            "exported_at": created,
            "events": [{
                "source_id": source, "seq": 1, "event_id": "evt-omega13-1",
                "event_type": "decision", "created_at": created, "payload": payload,
                "payload_hash": payload_hash, "previous_hash": "GENESIS",
                "event_hash": event_digest,
            }],
        }
        m = prepare_meta_nft_from_omega13_bundle(
            omega13_bundle=bundle, asset_id="omega13-asset",
            title="Ω13 event", asset_type="federated-evidence", version="1.0",
            contributors=self.kwargs["contributors"], rights=self.kwargs["rights"],
        )
        self.assertEqual(m["evidence_refs"][0]["module"], "Ω13/instance-alpha")
        self.assertEqual(m["evidence_refs"][0]["sha256"], event_digest)

    def test_omega13_bundle_rejects_tampering(self):
        source = "instance-alpha"
        payload = {"decision": "hold"}
        payload_hash = digest(canonical(payload))
        created = "2026-12-22T12:00:00+00:00"
        event_digest = event_hash(source, 1, "evt", "decision", created, payload_hash, "GENESIS")
        bundle = {
            "protocol": "CEUNIA_OMEGA13_FEDERATION_V1", "source_id": source,
            "exported_at": created,
            "events": [{
                "source_id": source, "seq": 1, "event_id": "evt",
                "event_type": "decision", "created_at": created, "payload": payload,
                "payload_hash": payload_hash, "previous_hash": "GENESIS",
                "event_hash": event_digest,
            }],
        }
        bundle["events"][0]["payload"]["decision"] = "advance"
        with self.assertRaises(ValueError):
            prepare_meta_nft_from_omega13_bundle(
                omega13_bundle=bundle, asset_id="bad", title="Bad",
                asset_type="federated-evidence", version="1.0",
                contributors=self.kwargs["contributors"], rights=self.kwargs["rights"],
            )

    def test_rejects_bad_evidence_hash(self):
        kw = dict(self.kwargs)
        kw["evidence_refs"] = [{"module":"CER","record_id":"bad","sha256":"no","evidence_state":"REPORTED"}]
        with self.assertRaises(ValueError): prepare_meta_nft(**kw)
    def test_rejects_unsupported_standard(self):
        kw = dict(self.kwargs); kw["token_standard"] = "ERC-20"
        with self.assertRaises(ValueError): prepare_meta_nft(**kw)

if __name__ == "__main__": unittest.main()
