"""Deterministic structural coherence kernel for CEUNIA.

Checks declared structure and provenance only. It does not interpret truth,
replace expert judgment, or produce a universal score.
"""
from __future__ import annotations
from collections import defaultdict
from typing import Any

_ALLOWED_RELATIONS = {"supports", "contradicts", "depends_on"}
_ALLOWED_CLAIM_TYPES = {"observation", "inference", "recommendation"}

def _require_list(payload: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value = payload.get(key, [])
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise ValueError(f"{key}_must_be_a_list_of_objects")
    return value

def _unique_index(items: list[dict[str, Any]], key: str, label: str) -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    for item in items:
        identifier = item.get(key)
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError(f"{label}_id_required")
        if identifier in index:
            raise ValueError(f"duplicate_{label}_id:{identifier}")
        index[identifier] = item
    return index

def assess_coherence(assessment: dict[str, Any]) -> dict[str, Any]:
    """Assess coherence, meta-coherence and co-herencia without auto-deciding."""
    if not isinstance(assessment, dict):
        raise ValueError("assessment_must_be_an_object")
    for field in ("assessment_id", "scope", "method_id", "method_version", "reviewer_id"):
        if not isinstance(assessment.get(field), str) or not assessment[field].strip():
            raise ValueError(f"{field}_required")

    criteria = _require_list(assessment, "criteria")
    claims = _require_list(assessment, "claims")
    relations = _require_list(assessment, "relations")
    perspectives = _require_list(assessment, "perspectives")
    criterion_index = _unique_index(criteria, "criterion_id", "criterion")
    claim_index = _unique_index(claims, "claim_id", "claim")
    perspective_index = _unique_index(perspectives, "actor_id", "perspective")

    findings: list[dict[str, str]] = []
    covered: set[str] = set()
    for claim_id, claim in claim_index.items():
        criterion_id = claim.get("criterion_id")
        if criterion_id not in criterion_index:
            findings.append({"layer":"coherence","code":"UNKNOWN_CRITERION","subject":claim_id})
        else:
            covered.add(criterion_id)
        if claim.get("claim_type", "observation") not in _ALLOWED_CLAIM_TYPES:
            raise ValueError(f"invalid_claim_type:{claim_id}")
        evidence_refs = claim.get("evidence_refs", [])
        if not isinstance(evidence_refs, list):
            raise ValueError(f"evidence_refs_must_be_a_list:{claim_id}")
        if not evidence_refs:
            findings.append({"layer":"coherence","code":"UNSUPPORTED_CLAIM","subject":claim_id})

    for criterion_id, criterion in criterion_index.items():
        if criterion.get("required", True) and criterion_id not in covered:
            findings.append({"layer":"coherence","code":"REQUIRED_CRITERION_UNCOVERED","subject":criterion_id})

    seen: set[tuple[str,str,str]] = set()
    contradictions: list[list[str]] = []
    for relation in relations:
        source, target = relation.get("from_claim"), relation.get("to_claim")
        kind = relation.get("relation_type")
        if kind not in _ALLOWED_RELATIONS:
            raise ValueError("invalid_relation_type")
        if source not in claim_index or target not in claim_index:
            findings.append({"layer":"coherence","code":"DANGLING_RELATION","subject":f"{source}->{target}"})
            continue
        if source == target:
            findings.append({"layer":"coherence","code":"SELF_RELATION","subject":source})
        signature = (source,target,kind)
        if signature in seen:
            findings.append({"layer":"coherence","code":"DUPLICATE_RELATION","subject":f"{source}->{target}"})
        seen.add(signature)
        if kind == "contradicts":
            contradictions.append([source,target])
            findings.append({"layer":"coherence","code":"CONTRADICTION_REQUIRES_REVIEW","subject":f"{source}<->{target}"})

    if not criteria:
        findings.append({"layer":"meta_coherence","code":"NO_EVALUATION_CRITERIA","subject":assessment["method_id"]})
    for criterion_id, criterion in criterion_index.items():
        if not isinstance(criterion.get("description"), str) or not criterion["description"].strip():
            findings.append({"layer":"meta_coherence","code":"CRITERION_WITHOUT_DEFINITION","subject":criterion_id})
    if not isinstance(assessment.get("created_at"), str) or not assessment["created_at"].strip():
        findings.append({"layer":"meta_coherence","code":"ASSESSMENT_TIMESTAMP_MISSING","subject":assessment["assessment_id"]})

    positions = {actor: str(item.get("position","")).strip() for actor,item in perspective_index.items()}
    distinct = {position for position in positions.values() if position}
    if len(positions) == 0:
        perspective_status = "NOT_ASSESSED"
    elif len(positions) == 1:
        perspective_status = "SINGLE_PERSPECTIVE"
    elif len(distinct) <= 1 and all(positions.values()):
        perspective_status = "MULTI_PERSPECTIVE_ALIGNED"
    else:
        perspective_status = "DIVERGENT_PERSPECTIVES"
        findings.append({"layer":"co_herencia","code":"PERSPECTIVES_REMAIN_DIVERGENT","subject":assessment["assessment_id"]})

    counts = {layer:sum(1 for item in findings if item["layer"] == layer)
              for layer in ("coherence","meta_coherence","co_herencia")}
    return {
        "assessment_id":assessment["assessment_id"],
        "status":"REVIEW_REQUIRED" if findings else "STRUCTURALLY_COHERENT",
        "perspective_status":perspective_status,
        "dimensions":{
            "coherence":{"criteria_total":len(criteria),"criteria_covered":len(covered),
                         "claims_total":len(claims),"contradiction_pairs":contradictions},
            "meta_coherence":{"method_id":assessment["method_id"],"method_version":assessment["method_version"],
                              "reviewer_id":assessment["reviewer_id"]},
            "co_herencia":{"perspectives_total":len(positions),"positions":positions},
        },
        "finding_counts":counts,
        "findings":findings,
    }
