"""CEUNIA Codex: typed code relations integrated with MetaCode Ω 2.0.

The Codex preserves representation, context and lineage. Evidence assessment
is delegated to an explicit conservative bridge; it never establishes truth.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Mapping

from .evolution import canonical_json, sha256_json

SCHEMA_VERSION = "CEUNIA-CODEX-1.1"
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


@dataclass(frozen=True)
class VisualModifiers:
    """Presentation-only metadata; it cannot alter evidence or claim meaning."""
    size: str | None = None
    color: str | None = None
    shape: str | None = None
    position: str | None = None
    highlight: str | None = None

    def __post_init__(self) -> None:
        for key, value in asdict(self).items():
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"visual_{key}_must_be_nonempty_text_or_none")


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
        for key, value in (("code_id", self.code_id), ("source", self.source)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key}_must_be_nonempty_text")
        if self.code_type not in CODE_TYPES:
            raise ValueError("unsupported_code_type")
        if self.evidence_class not in EVIDENCE_CLASSES:
            raise ValueError("unsupported_evidence_class")
        if self.claim_domain not in CLAIM_DOMAINS:
            raise ValueError("unsupported_claim_domain")
        if self.privacy_scope not in PRIVACY_SCOPES:
            raise ValueError("unsupported_privacy_scope")
        if self.code_type == "somatic" and self.privacy_scope != "restricted":
            raise ValueError("somatic_code_requires_restricted_privacy_scope")
        if not isinstance(self.visual, VisualModifiers):
            raise TypeError("visual_must_be_VisualModifiers")
        if not isinstance(self.context, Mapping) or not isinstance(self.metadata, Mapping):
            raise TypeError("context_and_metadata_must_be_mappings")
        if not isinstance(self.parent_code_ids, tuple):
            raise ValueError("parent_code_ids_must_be_unique_tuple")
        if any(not isinstance(item, str) or not item.strip() for item in self.parent_code_ids):
            raise ValueError("parent_code_ids_must_be_nonempty_strings")
        if len(set(self.parent_code_ids)) != len(self.parent_code_ids):
            raise ValueError("parent_code_ids_must_be_unique_tuple")
        if self.code_id in self.parent_code_ids:
            raise ValueError("code_cannot_be_its_own_parent")
        if not isinstance(self.transformation_history, tuple):
            raise TypeError("transformation_history_must_be_tuple")
        canonical_json(self.representation)
        canonical_json(dict(self.context))
        canonical_json(dict(self.metadata))
        canonical_json(list(self.transformation_history))

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["schema_version"] = SCHEMA_VERSION
        return result

    @property
    def content_hash(self) -> str:
        # Reuse the canonical hash implementation of MetaCode Ω 2.0.
        return sha256_json(self.to_dict())


@dataclass(frozen=True)
class CodeRelation:
    source_code_id: str
    target_code_id: str
    relation_type: str
    context: Mapping[str, Any] = field(default_factory=dict)
    evidence_code_id: str | None = None

    def __post_init__(self) -> None:
        if any(not isinstance(value, str) or not value.strip() for value in (
            self.source_code_id, self.target_code_id
        )):
            raise ValueError("relation_endpoints_required")
        if self.evidence_code_id is not None and (
            not isinstance(self.evidence_code_id, str) or not self.evidence_code_id.strip()
        ):
            raise ValueError("relation_evidence_code_id_invalid")
        if self.relation_type not in RELATION_TYPES:
            raise ValueError("unsupported_relation_type")
        if self.source_code_id == self.target_code_id and self.relation_type != "contains":
            raise ValueError("self_relation_only_allowed_for_contains")
        if not isinstance(self.context, Mapping):
            raise TypeError("relation_context_must_be_mapping")
        canonical_json(dict(self.context))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def assess_claim(code: CodeUnit) -> dict[str, Any]:
    """Conservative classification. Recorded evidence is never auto-validated."""
    if code.claim_domain == "metaphorical" or code.evidence_class == "metaphor":
        status, eligible = "METAPHOR_ONLY", False
    elif code.claim_domain == "subjective" or code.evidence_class == "subjective_report":
        status, eligible = "SUBJECTIVE_REPORT", False
    elif code.evidence_class == "observed_signal":
        status, eligible = "OBSERVED_SIGNAL_REQUIRES_DEFINED_MEASUREMENT", False
    elif code.claim_domain == "empirical" and code.evidence_class == "instrument_measurement":
        status, eligible = "MEASUREMENT_RECORDED_REQUIRES_METHOD_REVIEW", True
    elif code.claim_domain == "empirical" and code.evidence_class == "reproducible_experiment":
        status, eligible = "REPRODUCIBILITY_REPORTED_REQUIRES_AUDIT", True
    elif code.claim_domain == "empirical" and code.evidence_class == "independently_reproduced":
        status, eligible = "INDEPENDENT_REPRODUCTION_REPORTED_REQUIRES_AUDIT", True
    else:
        status, eligible = "INSUFFICIENT_EVIDENCE_FOR_EMPIRICAL_CLAIM", False
    return {
        "status": status,
        "eligible_as_empirical_input": eligible,
        "truth_validated": False,
        "source_code_id": code.code_id,
        "source_content_sha256": code.content_hash,
    }


def translate_code(
    source: CodeUnit, *, new_code_id: str, target_type: str, representation: Any,
    translator: str, context: Mapping[str, Any] | None = None,
) -> CodeUnit:
    if not isinstance(translator, str) or not translator.strip():
        raise ValueError("translator_required")
    history = source.transformation_history + ({
        "operation": "translate",
        "from_code_id": source.code_id,
        "translator": translator,
        "source_hash": source.content_hash,
    },)
    return CodeUnit(
        code_id=new_code_id, code_type=target_type, representation=representation,
        source=translator, evidence_class=source.evidence_class, claim_domain=source.claim_domain,
        context=dict(source.context) | dict(context or {}), visual=source.visual,
        privacy_scope=source.privacy_scope, parent_code_ids=(source.code_id,),
        transformation_history=history, metadata={"derived_from_hash": source.content_hash},
    )


def validate_relation_graph(codes: list[CodeUnit], relations: list[CodeRelation]) -> dict[str, Any]:
    ids = [code.code_id for code in codes]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate_code_id")
    known = set(ids)
    for code in codes:
        if set(code.parent_code_ids) - known:
            raise ValueError("unknown_parent_code_ids")

    # Parent lineage is a directed acyclic graph even when semantic relations
    # elsewhere in the Codex graph are allowed to be cyclic.
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(code_id: str) -> None:
        if code_id in visiting:
            raise ValueError("parent_lineage_cycle")
        if code_id in visited:
            return
        visiting.add(code_id)
        for parent_id in next(code for code in codes if code.code_id == code_id).parent_code_ids:
            visit(parent_id)
        visiting.remove(code_id)
        visited.add(code_id)

    for code in codes:
        visit(code.code_id)

    for relation in relations:
        if relation.source_code_id not in known or relation.target_code_id not in known:
            raise ValueError("relation_references_unknown_code")
        if relation.evidence_code_id is not None and relation.evidence_code_id not in known:
            raise ValueError("relation_references_unknown_evidence_code")
    graph = {
        "schema_version": SCHEMA_VERSION,
        "codes": [code.to_dict() for code in codes],
        "relations": [relation.to_dict() for relation in relations],
    }
    return {
        "valid": True,
        "code_count": len(codes),
        "relation_count": len(relations),
        "identity_preserved": True,
        "cycles_flattened": False,
        "graph_sha256": sha256_json(graph),
    }


def to_evolution_evidence(code: CodeUnit) -> dict[str, Any]:
    """Create a CER-compatible evidence note without claiming experiment validation.

    The note can be preserved in an experiment's notes/evidence metadata. The
    evolution registry remains the authority for experiment-level PA decisions.
    """
    assessment = assess_claim(code)
    payload = {
        "schema_version": SCHEMA_VERSION,
        "kind": "codex_evidence_note",
        "code": code.to_dict(),
        "assessment": assessment,
    }
    return {**payload, "note_sha256": sha256_json(payload)}
