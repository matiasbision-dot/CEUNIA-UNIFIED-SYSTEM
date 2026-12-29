"""Fail-closed validation for the CEUNIA capability registry.

This module intentionally uses only the Python standard library. JSON Schema is
published alongside it for external tooling; this validator enforces the
critical invariants even when optional dependencies are unavailable.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Mapping

STATES = {
    "DISCOVERED", "DOCUMENTED", "SPECIFIED", "IMPLEMENTED_LOCAL",
    "TESTED_LOCAL", "CONNECTED_STAGING", "VERIFIED_STAGING",
    "DEPLOYED_PRODUCTION", "OPERATIONAL", "DEPRECATED",
}
PRIORITIES = {"P0", "P1", "P2", "P3"}
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


class CapabilityRegistryError(ValueError):
    """Raised when registry structure or governance invariants are invalid."""


def validate_registry(data: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(data, Mapping):
        raise CapabilityRegistryError("registry_must_be_object")
    required = {
        "catalog_id", "version", "created_at", "owner", "conceptual_author",
        "technical_assistance", "status", "epistemic_states",
        "admission_policy", "capabilities",
    }
    if set(data) != required:
        raise CapabilityRegistryError("registry_fields_mismatch")
    if data["catalog_id"] != "CEUNIA-UNIVERSAL-CAPABILITY-CATALOG":
        raise CapabilityRegistryError("invalid_catalog_id")
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(data["version"])):
        raise CapabilityRegistryError("invalid_semver")
    policy = data["admission_policy"]
    expected_policy = {
        "discovery_grants_permission": False,
        "planning_executes": False,
        "human_approval_for_external_side_effects": True,
        "unknown_evidence_promoted_automatically": False,
        "secrets_in_repository": False,
        "main_mutation_without_review": False,
    }
    if not isinstance(policy, Mapping) or dict(policy) != expected_policy:
        raise CapabilityRegistryError("unsafe_admission_policy")
    states = data["epistemic_states"]
    if not isinstance(states, list) or not states or len(states) != len(set(states)):
        raise CapabilityRegistryError("invalid_epistemic_states")
    if any(state not in STATES for state in states):
        raise CapabilityRegistryError("unknown_epistemic_state")
    capabilities = data["capabilities"]
    if not isinstance(capabilities, list) or not capabilities:
        raise CapabilityRegistryError("capabilities_must_be_nonempty")
    seen: set[str] = set()
    for item in capabilities:
        if not isinstance(item, Mapping):
            raise CapabilityRegistryError("capability_must_be_object")
        required_item = {"id", "name", "origin", "status_in_ceunia", "priority", "provides", "ceunia_mapping", "missing"}
        allowed_item = required_item | {"version_reference", "side_effect_policy"}
        if not required_item.issubset(item) or set(item) - allowed_item:
            raise CapabilityRegistryError("capability_fields_mismatch")
        ident = item["id"]
        if not isinstance(ident, str) or not ID_PATTERN.fullmatch(ident) or ident in seen:
            raise CapabilityRegistryError("invalid_or_duplicate_capability_id")
        seen.add(ident)
        if item["status_in_ceunia"] not in STATES:
            raise CapabilityRegistryError("invalid_capability_state")
        if item["priority"] not in PRIORITIES:
            raise CapabilityRegistryError("invalid_priority")
        for field in ("name", "origin"):
            if not isinstance(item[field], str) or not item[field].strip():
                raise CapabilityRegistryError("invalid_capability_" + field)
        for field in ("provides", "ceunia_mapping", "missing"):
            values = item[field]
            if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
                raise CapabilityRegistryError("invalid_capability_" + field)
    return {"valid": True, "capability_count": len(capabilities), "ids": sorted(seen)}


def load_and_validate(path: str | Path) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CapabilityRegistryError("registry_load_failed") from exc
    return validate_registry(data)
