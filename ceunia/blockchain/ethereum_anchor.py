"""Prepare and verify Ethereum-compatible anchors for CEUNIA CER artifacts.
Never broadcasts transactions or handles private keys."""
from __future__ import annotations
import hashlib, json, re
from typing import Any, Mapping
_HEX32 = re.compile(r"^[0-9a-fA-F]{64}$")
_ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")

def _hash(value: str, field: str) -> str:
    if not isinstance(value, str) or not _HEX32.fullmatch(value):
        raise ValueError(f"{field}_must_be_32_byte_hex")
    return value.lower()

def prepare_ethereum_anchor(cer_bundle: Mapping[str, Any], *, chain_id: int, network: str, contract_address: str | None = None) -> dict[str, Any]:
    """Prepare an offline manifest. No RPC, wallet, signing, or broadcast."""
    if isinstance(chain_id, bool) or not isinstance(chain_id, int) or chain_id <= 0:
        raise ValueError("chain_id_must_be_positive_integer")
    if not isinstance(network, str) or not network.strip():
        raise ValueError("network_required")
    digest = _hash(cer_bundle.get("bundle_sha256"), "bundle_sha256")
    if contract_address is not None and not _ADDRESS.fullmatch(contract_address):
        raise ValueError("contract_address_invalid")
    return {"schema":"ceunia.ethereum.anchor.v1","status":"PREPARED_NOT_BROADCAST",
      "artifact":{"type":"CEUNIA_CER_BUNDLE","sha256":digest,"digest_bytes32":"0x"+digest},
      "ethereum":{"chain_id":chain_id,"network":network.strip(),
        "contract_address":contract_address.lower() if contract_address else None,
        "transaction_hash":None,"block_number":None,"block_hash":None},
      "proof_scope":"A confirmed digest supports integrity/existence from its confirmed block onward; it does not prove authorship, originality, source truth, or independent reproduction.",
      "transaction_submission":"REQUIRES_EXPLICIT_OPERATOR_AUTHORIZATION"}

def verify_anchor_receipt(manifest: Mapping[str, Any], receipt: Mapping[str, Any]) -> bool:
    if manifest.get("schema") != "ceunia.ethereum.anchor.v1":
        raise ValueError("unsupported_anchor_schema")
    tx, block = receipt.get("transactionHash"), receipt.get("blockHash")
    if not isinstance(tx,str) or not _HEX32.fullmatch(tx.removeprefix("0x")):
        raise ValueError("receipt_transaction_hash_invalid")
    if not isinstance(block,str) or not _HEX32.fullmatch(block.removeprefix("0x")):
        raise ValueError("receipt_block_hash_invalid")
    if receipt.get("status") not in (1,"0x1","0x01"): return False
    eth = manifest.get("ethereum", {})
    if eth.get("transaction_hash") not in (None,tx.lower()): return False
    if eth.get("chain_id") != receipt.get("chainId",eth.get("chain_id")): return False
    return isinstance(receipt.get("blockNumber"),(int,str))

def anchor_manifest_sha256(manifest: Mapping[str, Any]) -> str:
    raw=json.dumps(manifest,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()