"""CEUNIA Codex: typed relations between heterogeneous codes.

The module preserves source identity and provenance. It validates structure,
not the truth of claims or the scientific validity of measurements.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Any, Mapping

SCHEMA_VERSION = "CEUNIA-CODEX-1.0"
CODE_TYPES = frozenset({
    "linguistic", "logical", "numeric", "binary", "programming", "symbolic",
    "visual", "spatial", "temporal", "sonic", "somatic", "semantic",
    "contextual", "evidence", "procedural", "meta",
})
EVIDENCE_CLASSES = frozenset({
    "metaphor", "subjective_report", "observed_signal", "instrument_measurement",
    "reproducible_experiment", "independently_reproduced",
})
CLAIM_DOMAINS = frozenset({"metaphorical", "subjective", "empirical", "operational"})
PRIVACY_SCOPES = frozenset({"public", "internal", "restricted"})
RELATION_TYPES = frozenset({
    "contains", "interprets", "translates", "contextualizes", "equivalent_to",
    "contradicts", "supports", "derived_from", "regulates", "measures",
})


def _jsonable(value: Any) -> Any:
    json.dumps(value, ensure_ascii=False, allow_nan=False)
    return value


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def sha256_record(value: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class VisualModifiers:
    """Visual metadata modifies presentation, never the underlying meaning."""
    size: str | None = None
    color: str | None = None
    shape: str | None = None
    position: str | None = None
    highlight: str | None = None

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"visual_{name}_must_be_nonempty_text_or_none")


@dataclass(frozen=True)
class CodeUnit:
    code_id: str
    code_type: str
    representation: Any
    source: str
    evidence_class: str
    claim_domain: str
    context: Mapping[str, Any] = field(default_factory=dict)
    visual: VisualModifiers = field(default_factory=VisualModifiers)
    privacy_scope: str = "internal"
    parent_code_ids: tuple[str, ...] = ()
    transformation_history: tuple[Mapping[str, Any], ...] = ()
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name, value in (("code_id", self.code_id), ("source", self.source)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_must_be_nonempty_text")
        if self.code_type not in CODE_TYPES:
            raise ValueError("unsupported_code_type")
        if self.evidence_class not in EVIDENCE_CLASSES:
            raise ValueError("unsupported_evidence_class")
        if self.claim_domain not in CLAIM_DOMAINS:
            raise ValueError("unsupported_claim_domain")
        if self.privacy_scope not in PRIVACY_SCOPES:
            raise ValueError("unsupported_privacy_scope")
        if not isinstance(self.context, Mapping) or not isinstance(self.metadata, Mapping):
            raise TypeError("context_and_metadata_must_be_mappings")
        if not isinstance(self.visual, VisualModifiers):
            raise TypeError("visual_must_be_VisualModifiers")
        if not isinstance(self.parent_code_ids, tuple) or len(set(self.parent_code_ids)) != len(self.parent_code_ids):
            raise ValueError("parent_code_ids_must_be_unique_tuple")
        if self.code_id in self.parent_code_ids:
            raise ValueError("code_cannot_be_its_own_parent")
        if not isinstance(self.transformation_history, tuple):
            raise TypeError("transformation_history_must_be_tuple")
        _jsonable(self.representation)
        _jsonable(dict(self.context))
        _jsonable(dict(self.metadata))
        _jsonable(list(self.transformation_history))

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["schema_version"] = SCHEMA_VERSION
        return result

    @property
    def content_hash(self) -> str:
        return sha256_record(self.to_dict())


@dataclass(frozen=True)
class CodeRelation:
    source_code_id: str
    target_code_id: str
    relation_type: str
    context: Mapping[str, Any] = field(default_factory=dict)
    evidence_code_id: str | None = None

    def __post_init__(self) -> None:
        if not self.source_code_id or not self.target_code_id:
            raise ValueError("relation_endpoints_required")
        if self.source_code_id == self.target_code_id and self.relation_type != "contains":
            raise ValueError("self_relation_only_allowed_for_contains")
        if self.relation_type not in RELATION_TYPES:
            raise ValueError("unsupported_relation_type")
        if not isinstance(self.context, Mapping):
            raise TypeError("relation_context_must_be_mapping")
        _jsonable(dict(self.context))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def assess_claim(code: CodeUnit) -> dict[str, str | bool]:
    """Return an evidence-aware handling rule; never infer truth from a label."""
    if code.claim_domain == "metaphorical" or code.evidence_class == "metaphor":
        status, empirical_use = "METAPHOR_ONLY", False
    elif code.claim_domain == "subjective" or code.evidence_class == "subjective_report":
        status, empirical_use = "SUBJECTIVE_REPORT", False
    elif code.claim_domain == "empirical" and code.evidence_class in {
        "instrument_measurement", "reproducible_experiment", "independently_reproduced"
    }:
        status, empirical_use = "EMPIRICAL_EVIDENCE_RECORDED_NOT_AUTOMATICALLY_VALIDATED", True
    elif code.claim_domain == "operational":
        status = "OPERATIONAL_OBSERVATION_REQUIRES_DEFINED_MEASUREMENT"
        empirical_use = code.evidence_class in {
            "instrument_measurement", "reproducible_experiment", "independently_reproduced"
        }
    else:
        status, empirical_use = "INSUFFICIENT_EVIDENCE_FOR_EMPIRICAL_CLAIM", False
    return {"status": status, "eligible_as_empirical_input": empirical_use, "truth_validated": False}


def translate_code(source: CodeUnit, *, new_code_id: str, target_type: str,
                   representation: Any, translator: str, context: Mapping[str, Any] | None = None) -> CodeUnit:
    """Create a derived code while retaining explicit lineage to the source."""
    if not translator or not translator.strip():
        raise ValueError("translator_required")
    history = source.transformation_history + ({
        "operation": "translate", "from_code_id": source.code_id,
        "translator": translator, "source_hash": source.content_hash,
    },)
    return CodeUnit(
        code_id=new_code_id, code_type=target_type, representation=representation,
        source=translator, evidence_class=source.evidence_class, claim_domain=source.claim_domain,
        context=dict(source.context) | dict(context or {}), visual=source.visual,
        privacy_scope=source.privacy_scope, parent_code_ids=(source.code_id,),
        transformation_history=history, metadata={"derived_from_hash": source.content_hash},
    )


def validate_relation_graph(codes: list[CodeUnit], relations: list[CodeRelation]) -> dict[str, Any]:
    """Check referential integrity and preserve cycles rather than silently flattening them."""
    ids = [code.code_id for code in codes]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_code_id")
    known = set(ids)
    for code in codes:
        missing = set(code.parent_code_ids) - known
        if missing:
            raise ValueError(f"unknown_parent_code_ids:{','.join(sorted(missing))}")
    for relation in relations:
        if relation.source_code_id not in known or relation.target_code_id not in known:
            raise ValueError("relation_references_unknown_code")
        if relation.evidence_code_id is not None and relation.evidence_code_id not in known:
            raise ValueError("relation_references_unknown_evidence_code")
    graph = {"codes": [c.to_dict() for c in codes], "relations": [r.to_dict() for r in relations]}
    return {"valid": True, "code_count": len(codes), "relation_count": len(relations),
            "identity_preserved": True, "cycles_flattened": False, "graph_sha256": sha256_record(graph)}
