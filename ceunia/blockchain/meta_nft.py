"""Prepare content-addressed CEUNIA MetaNFT records.
Offline-only: no minting, signing, key handling, RPC, or rights transfer."""
from __future__ import annotations
import hashlib, json, re
from typing import Any, Mapping

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_ALLOWED_STANDARDS = {"ERC-721", "ERC-1155"}
_ALLOWED_STATES = {"OBSERVED","REPORTED","SIMULATED","REPRODUCED","INDEPENDENTLY_REVIEWED","UNKNOWN","NEGATIVE"}

def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()

def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_required")
    return value.strip()

def _evidence_refs(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list) or not value:
        raise ValueError("evidence_refs_must_be_non_empty_list")
    output, seen = [], set()
    for i, item in enumerate(value):
        if not isinstance(item, Mapping):
            raise ValueError(f"evidence_ref_{i}_must_be_mapping")
        ref = {
            "module": _text(item.get("module"), f"evidence_ref_{i}_module"),
            "record_id": _text(item.get("record_id"), f"evidence_ref_{i}_record_id"),
            "sha256": _text(item.get("sha256"), f"evidence_ref_{i}_sha256").lower(),
            "evidence_state": _text(item.get("evidence_state"), f"evidence_ref_{i}_evidence_state").upper(),
        }
        if not _SHA256.fullmatch(ref["sha256"]):
            raise ValueError(f"evidence_ref_{i}_sha256_invalid")
        if ref["evidence_state"] not in _ALLOWED_STATES:
            raise ValueError(f"evidence_ref_{i}_evidence_state_invalid")
        key = (ref["module"], ref["record_id"])
        if key in seen:
            raise ValueError("duplicate_evidence_reference")
        seen.add(key)
        output.append(ref)
    return sorted(output, key=lambda x: (x["module"], x["record_id"]))

def prepare_meta_nft(*, asset_id: str, title: str, asset_type: str, version: str,
                     evidence_refs: list[Mapping[str, Any]], contributors: list[Mapping[str, Any]],
                     rights: Mapping[str, Any], token_standard: str = "ERC-721",
                     parent_asset_id: str | None = None,
                     relationships: list[Mapping[str, Any]] | None = None,
                     attestations: list[Mapping[str, Any]] | None = None,
                     network: str = "sepolia", chain_id: int = 11155111) -> dict[str, Any]:
    """Build deterministic metadata; never mints or asserts ownership."""
    asset_id, title = _text(asset_id, "asset_id"), _text(title, "title")
    asset_type, version = _text(asset_type, "asset_type"), _text(version, "version")
    if token_standard not in _ALLOWED_STANDARDS:
        raise ValueError("token_standard_must_be_ERC721_or_ERC1155")
    if isinstance(chain_id, bool) or not isinstance(chain_id, int) or chain_id <= 0:
        raise ValueError("chain_id_must_be_positive_integer")
    if not isinstance(contributors, list) or not contributors:
        raise ValueError("contributors_must_be_non_empty_list")
    normalized_contributors = []
    for i, item in enumerate(contributors):
        if not isinstance(item, Mapping):
            raise ValueError(f"contributor_{i}_must_be_mapping")
        normalized_contributors.append({
            "contributor_id": _text(item.get("contributor_id"), f"contributor_{i}_id"),
            "role": _text(item.get("role"), f"contributor_{i}_role"),
            "attribution_basis": _text(item.get("attribution_basis"), f"contributor_{i}_attribution_basis"),
        })
    normalized_contributors.sort(key=lambda x: (x["contributor_id"], x["role"]))
    if not isinstance(rights, Mapping):
        raise ValueError("rights_must_be_mapping")
    normalized_rights = {
        "rights_statement": _text(rights.get("rights_statement"), "rights_statement"),
        "license": rights.get("license"),
        "commercial_use": rights.get("commercial_use", "UNSPECIFIED"),
        "transfer_policy": rights.get("transfer_policy", "NOT_GRANTED_BY_TOKEN"),
    }
    if normalized_rights["license"] is not None and not isinstance(normalized_rights["license"], str):
        raise ValueError("license_must_be_text_or_null")
    if not isinstance(normalized_rights["commercial_use"], str) or not isinstance(normalized_rights["transfer_policy"], str):
        raise ValueError("rights_policy_fields_must_be_text")
    normalized_relationships = []
    for i, item in enumerate(relationships or []):
        if not isinstance(item, Mapping):
            raise ValueError(f"relationship_{i}_must_be_mapping")
        normalized_relationships.append({
            "relation": _text(item.get("relation"), f"relationship_{i}_relation"),
            "target_asset_id": _text(item.get("target_asset_id"), f"relationship_{i}_target_asset_id"),
            "target_version": _text(item.get("target_version"), f"relationship_{i}_target_version"),
        })
    normalized_relationships.sort(key=lambda x: (x["relation"], x["target_asset_id"], x["target_version"]))
    normalized_attestations = []
    for i, item in enumerate(attestations or []):
        if not isinstance(item, Mapping):
            raise ValueError(f"attestation_{i}_must_be_mapping")
        normalized_attestations.append({
            "service": _text(item.get("service"), f"attestation_{i}_service"),
            "uid": _text(item.get("uid"), f"attestation_{i}_uid"),
            "schema": _text(item.get("schema"), f"attestation_{i}_schema"),
        })
    normalized_attestations.sort(key=lambda x: (x["service"], x["uid"]))
    content = {
        "schema": "ceunia.meta_nft.asset.v1",
        "asset_id": asset_id, "title": title, "asset_type": asset_type, "version": version,
        "parent_asset_id": _text(parent_asset_id, "parent_asset_id") if parent_asset_id is not None else None,
        "evidence_refs": _evidence_refs(evidence_refs), "contributors": normalized_contributors,
        "relationships": normalized_relationships, "attestations": normalized_attestations,
        "rights": normalized_rights,
        "tokenization_target": {
            "standard": token_standard, "network": _text(network, "network"), "chain_id": chain_id,
            "status": "PREPARED_NOT_MINTED", "contract_address": None, "token_id": None, "token_uri": None,
        },
        "proof_boundaries": [
            "Metadata hashes support content integrity, not source truth or authorship.",
            "Contributor entries are declared attribution, not identity verification.",
            "An NFT does not itself transfer copyright, license, commercial rights, or governance power.",
            "A MetaNFT is a versioned evidence and relationship record, not proof of subjective AI consciousness.",
            "No token has been minted and no blockchain transaction has been broadcast.",
        ],
    }
    return {**content, "meta_nft_sha256": sha256_json(content), "manifest_status": "PREPARED_NOT_MINTED"}

def verify_meta_nft_manifest(manifest: Mapping[str, Any]) -> bool:
    """Verify local integrity only, not identity, rights, or chain state."""
    if not isinstance(manifest, Mapping):
        raise ValueError("manifest_must_be_mapping")
    expected = manifest.get("meta_nft_sha256")
    if not isinstance(expected, str) or not _SHA256.fullmatch(expected):
        raise ValueError("meta_nft_sha256_invalid")
    content = {k: v for k, v in manifest.items() if k not in {"meta_nft_sha256", "manifest_status"}}
    return sha256_json(content) == expected

def prepare_meta_nft_ethereum_anchor(manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Reuse the existing offline Ethereum CER anchor builder."""
    if not verify_meta_nft_manifest(manifest):
        raise ValueError("meta_nft_manifest_integrity_check_failed")
    from ceunia.blockchain.ethereum_anchor import prepare_ethereum_anchor
    return prepare_ethereum_anchor(
        {"bundle_sha256": manifest["meta_nft_sha256"]},
        chain_id=manifest["tokenization_target"]["chain_id"],
        network=manifest["tokenization_target"]["network"],
        artifact_type="CEUNIA_META_NFT",
    )

def prepare_meta_nft_from_cer_bundle(*, cer_bundle: Mapping[str, Any], cer_record_id: str,
                                     evidence_state: str, asset_id: str, title: str,
                                     asset_type: str, version: str,
                                     contributors: list[Mapping[str, Any]],
                                     rights: Mapping[str, Any], **kwargs: Any) -> dict[str, Any]:
    """Create a MetaNFT directly from a CER bundle digest, preserving its evidence state."""
    if not isinstance(cer_bundle, Mapping):
        raise ValueError("cer_bundle_must_be_mapping")
    digest = cer_bundle.get("bundle_sha256")
    if not isinstance(digest, str) or not _SHA256.fullmatch(digest.lower()):
        raise ValueError("cer_bundle_sha256_invalid")
    return prepare_meta_nft(
        asset_id=asset_id, title=title, asset_type=asset_type, version=version,
        evidence_refs=[{
            "module": "CER/MetaCode", "record_id": _text(cer_record_id, "cer_record_id"),
            "sha256": digest.lower(), "evidence_state": evidence_state,
        }],
        contributors=contributors, rights=rights, **kwargs,
    )
