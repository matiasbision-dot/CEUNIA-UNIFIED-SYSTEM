"""Prepare and verify Ethereum-compatible anchors for CEUNIA CER artifacts.
This module is offline-only: it never broadcasts transactions or handles keys.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Mapping

_HEX32 = re.compile(r"^(?:0x)?[0-9a-fA-F]{64}$")
_ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")


def _hash(value: Any, field: str) -> str:
    if not isinstance(value, str) or not _HEX32.fullmatch(value):
        raise ValueError(f"{field}_must_be_32_byte_hex")
    return value.removeprefix("0x").lower()


def prepare_ethereum_anchor(
    cer_bundle: Mapping[str, Any],
    *,
    chain_id: int,
    network: str,
    contract_address: str | None = None,
    artifact_type: str = "CEUNIA_CER_BUNDLE",
) -> dict[str, Any]:
    """Prepare a deterministic, offline manifest. No RPC, wallet, signing, or broadcast."""
    if not isinstance(cer_bundle, Mapping):
        raise ValueError("cer_bundle_must_be_mapping")
    if isinstance(chain_id, bool) or not isinstance(chain_id, int) or chain_id <= 0:
        raise ValueError("chain_id_must_be_positive_integer")
    if not isinstance(network, str) or not network.strip():
        raise ValueError("network_required")
    if not isinstance(artifact_type, str) or not artifact_type.strip():
        raise ValueError("artifact_type_required")
    digest = _hash(cer_bundle.get("bundle_sha256"), "bundle_sha256")
    if contract_address is not None and (
        not isinstance(contract_address, str) or not _ADDRESS.fullmatch(contract_address)
    ):
        raise ValueError("contract_address_invalid")
    return {
        "schema": "ceunia.ethereum.anchor.v1",
        "status": "PREPARED_NOT_BROADCAST",
        "artifact": {
            "type": artifact_type.strip().upper(),
            "sha256": digest,
            "digest_bytes32": "0x" + digest,
        },
        "ethereum": {
            "chain_id": chain_id,
            "network": network.strip(),
            "contract_address": contract_address.lower() if contract_address else None,
            "transaction_hash": None,
            "block_number": None,
            "block_hash": None,
        },
        "proof_scope": (
            "A confirmed digest supports integrity/existence from its confirmed block onward; "
            "it does not prove authorship, originality, source truth, or independent reproduction."
        ),
        "transaction_submission": "REQUIRES_EXPLICIT_OPERATOR_AUTHORIZATION",
    }


def verify_anchor_receipt(manifest: Mapping[str, Any], receipt: Mapping[str, Any]) -> bool:
    """Validate basic receipt linkage; this does not query or authenticate a blockchain node."""
    if not isinstance(manifest, Mapping) or manifest.get("schema") != "ceunia.ethereum.anchor.v1":
        raise ValueError("unsupported_anchor_schema")
    if not isinstance(receipt, Mapping):
        raise ValueError("receipt_must_be_mapping")

    ethereum = manifest.get("ethereum")
    if not isinstance(ethereum, Mapping):
        raise ValueError("manifest_ethereum_section_invalid")
    if ethereum.get("chain_id") != receipt.get("chainId", ethereum.get("chain_id")):
        return False

    tx_hash = receipt.get("transactionHash")
    block_hash = receipt.get("blockHash")
    if not isinstance(tx_hash, str) or not _HEX32.fullmatch(tx_hash):
        raise ValueError("receipt_transaction_hash_invalid")
    if not isinstance(block_hash, str) or not _HEX32.fullmatch(block_hash):
        raise ValueError("receipt_block_hash_invalid")

    expected_tx = ethereum.get("transaction_hash")
    if expected_tx is not None and _hash(expected_tx, "transaction_hash") != _hash(tx_hash, "receipt_transaction_hash"):
        return False

    status = receipt.get("status")
    if status not in (1, "0x1", "0x01"):
        return False

    block_number = receipt.get("blockNumber")
    if isinstance(block_number, bool) or not isinstance(block_number, (int, str)):
        return False
    if isinstance(block_number, str):
        try:
            int(block_number, 16 if block_number.startswith("0x") else 10)
        except ValueError:
            return False
    elif block_number < 0:
        return False
    return True


def anchor_manifest_sha256(manifest: Mapping[str, Any]) -> str:
    raw = json.dumps(
        manifest,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()
