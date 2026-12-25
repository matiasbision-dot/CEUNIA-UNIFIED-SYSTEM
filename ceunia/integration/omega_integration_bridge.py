"""Typed linkage across Living Memory, recursive CER and Punto Albedrío.

This adapter links already-produced artifacts. It does not create proposals,
make decisions, authorize actions, or execute work. An optional adapter persists
links through the local SQLite-backed Ω12 Living Memory ledger.
"""
from __future__ import annotations

from typing import Any, Mapping
import json

from ceunia.metacode.evolution import sha256_json

LINK_SCHEMA = "CEUNIA-OMEGA-INTEGRATION-LINK-1.0"
CER_SCHEMA = "CEUNIA-RECURSIVE-EVOLUTION-CER-1.0"
MEMORY_SCHEMA = "ceunia.recursive-living-memory.v1"
CYCLE_SCHEMA = "ceunia.temporal-opportunity-cycle.v1"


def _require_mapping(value: Any, code: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(code)
    return value


def validate_memory(memory: Mapping[str, Any]) -> None:
    _require_mapping(memory, "invalid_recursive_memory")
    if memory.get("schema") != MEMORY_SCHEMA or not isinstance(memory.get("episodes"), list):
        raise ValueError("invalid_recursive_memory")
    expected = sha256_json({key: value for key, value in memory.items() if key != "memory_hash"})
    if memory.get("memory_hash") != expected:
        raise ValueError("memory_integrity_check_failed")


def validate_temporal_cycle(cycle: Mapping[str, Any]) -> None:
    _require_mapping(cycle, "invalid_temporal_cycle")
    if cycle.get("schema") != CYCLE_SCHEMA:
        raise ValueError("unsupported_temporal_cycle_schema")
    required = ("past", "present", "future", "events")
    if any(key not in cycle for key in required):
        raise ValueError("temporal_cycle_identity_fields_required")
    identity = {key: cycle[key] for key in ("schema", "past", "present", "future", "events")}
    expected = sha256_json(identity)
    if cycle.get("cycle_sha256") != expected:
        raise ValueError("temporal_cycle_integrity_check_failed")
    if cycle.get("cycle_id") != "temporal-cycle-" + expected[:20]:
        raise ValueError("temporal_cycle_id_integrity_check_failed")


def validate_recursive_cer(cer: Mapping[str, Any]) -> None:
    _require_mapping(cer, "invalid_recursive_cer")
    if cer.get("schema") != CER_SCHEMA:
        raise ValueError("unsupported_recursive_cer_schema")
    expected = sha256_json({key: value for key, value in cer.items() if key != "cer_sha256"})
    if cer.get("cer_sha256") != expected:
        raise ValueError("recursive_cer_integrity_check_failed")
    if cer.get("execution_performed") is not False:
        raise ValueError("execution_must_remain_false")
    if not isinstance(cer.get("decision"), Mapping):
        raise ValueError("cer_decision_required")




class Omega12LivingMemoryStoreAdapter:
    """Persist bridge records through LivingMemoryEngine and its Ω12 ledger.

    The adapter stores the serialized link as an observed relation record. The
    bridge payload digest remains distinct from the ledger event hash.
    """

    def __init__(self, *, engine: Any) -> None:
        if not callable(getattr(engine, "store", None)) or not callable(getattr(engine, "verify", None)):
            raise TypeError("living_memory_engine_store_and_verify_required")
        self.engine = engine

    def store(self, record: Mapping[str, Any]) -> dict[str, Any]:
        _require_mapping(record, "invalid_integration_link_record")
        link_digest = record.get("link_sha256")
        if (not isinstance(link_digest, str) or len(link_digest) != 64
                or any(char not in "0123456789abcdef" for char in link_digest)):
            raise ValueError("integration_link_digest_required")
        content = json.dumps(dict(record), ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        stored = self.engine.store(
            content=content,
            memory_type="relation",
            source="CEUNIA_OMEGA_INTEGRATION_BRIDGE",
            confidence=1.0,
            tags=("integration_link", "temporal_cycle", "living_memory", "cer"),
            evidence_refs=(link_digest,),
            status="observed",
            context="Persistent artifact linkage; link_sha256 covers the bridge payload.",
        )
        if not isinstance(stored, Mapping) or not stored.get("event_id") or not stored.get("event_hash"):
            raise RuntimeError("living_memory_persistence_reference_missing")
        verification = self.engine.verify()
        if verification.get("valid") is not True:
            raise RuntimeError("living_memory_ledger_verification_failed")
        return {
            "memory_id": stored.get("memory_id"),
            "event_id": stored["event_id"],
            "event_hash": stored["event_hash"],
            "ledger_verified": True,
        }

class CEUNIAOmegaIntegrationBridge:
    """Validate and persist a reference link between existing CEUNIA artifacts."""

    def __init__(self, *, memory_store: Any) -> None:
        if not callable(getattr(memory_store, "store", None)):
            raise TypeError("memory_store_method_required")
        self.memory_store = memory_store

    def link_assessment(
        self,
        *,
        cycle: Mapping[str, Any],
        living_memory: Mapping[str, Any],
        episode_id: str,
        cer: Mapping[str, Any],
    ) -> dict[str, Any]:
        validate_temporal_cycle(cycle)
        validate_memory(living_memory)
        validate_recursive_cer(cer)

        episode = next(
            (item for item in living_memory["episodes"]
             if item.get("episode_id") == episode_id),
            None,
        )
        if episode is None:
            raise ValueError("episode_not_found")
        if episode.get("cycle_id") != cycle.get("cycle_id"):
            raise ValueError("episode_cycle_id_mismatch")
        if episode.get("cycle_hash") != cycle.get("cycle_sha256"):
            raise ValueError("episode_cycle_hash_mismatch")
        if not cer.get("observation_event_ids") or not cer.get("observation_hashes"):
            raise ValueError("cer_observation_references_required")

        decision = cer["decision"]
        decision_status = decision.get("status", "unknown")
        review_required = bool(cer.get("human_review_required")) or decision_status in {
            "human_review", "abstain"
        }
        persistent_store = isinstance(self.memory_store, Omega12LivingMemoryStoreAdapter)
        payload = {
            "schema": LINK_SCHEMA,
            "persistence_mode": "omega12_sqlite_hash_chain" if persistent_store else "injected_store_unspecified",
            "cycle_id": cycle.get("cycle_id"),
            "cycle_sha256": cycle.get("cycle_sha256"),
            "episode_id": episode_id,
            "memory_sha256": living_memory["memory_hash"],
            "cer_sha256": cer["cer_sha256"],
            "decision_status": decision_status,
            "point_albedrio_state": "human_review_required" if review_required else "evaluated",
            "human_review_required": review_required,
            "authorized": False,
            "execution_performed": False,
            "state_boundary": {
                "proposed": True,
                "evaluated": True,
                "authorized": False,
                "executed": False,
            },
            "limitations": [
                "linkage_validates_artifact_references_not_source_truth",
                "omega12_hash_chain_is_not_a_signature_or_trusted_timestamp" if persistent_store
                else "injected_memory_store_may_be_volatile",
                "human_authorization_is_not_granted_by_this_bridge",
                "no_action_is_executed",
            ],
        }
        record = {**payload, "link_sha256": sha256_json(payload)}
        stored = self.memory_store.store({"record_type": "ceunia_omega_integration_link", **record})
        if stored is False or stored is None:
            raise RuntimeError("integration_link_store_rejected")
        if isinstance(stored, Mapping) and stored.get("event_id") and stored.get("event_hash"):
            record["storage_ref"] = {
                "memory_id": stored.get("memory_id"),
                "event_id": stored["event_id"],
                "event_hash": stored["event_hash"],
                "ledger_verified": stored.get("ledger_verified") is True,
            }
        return record
