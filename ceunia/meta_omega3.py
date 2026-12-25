"""META-OMEGA3: typed multidimensional relations and third-order observation.

This is an operational model of self-observation, not a claim of subjective
consciousness. Domain-specific dimensions retain their own units and semantics;
the kernel only validates declared relations and graph structure.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import hashlib
import json
import math
from typing import Any, Mapping

DIMENSIONS = {
    "geometry", "merkaba", "earth_unfolding", "digital_heart",
    "time", "space", "consciousness",
}
PROVENANCE = {"observed", "simulated", "derived", "hypothesis"}
RELATION_STATUS = {"candidate", "supported", "rejected"}


def _timestamp(value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp is required")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")


def _canonical_hash(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class DimensionState:
    dimension_id: str
    observed_at: str
    values: Mapping[str, Any]
    units: Mapping[str, str]
    provenance: str = "hypothesis"

    def validate(self) -> None:
        if self.dimension_id not in DIMENSIONS:
            raise ValueError(f"unsupported dimension: {self.dimension_id}")
        _timestamp(self.observed_at)
        if self.provenance not in PROVENANCE:
            raise ValueError("invalid provenance")
        if not isinstance(self.values, Mapping) or not self.values:
            raise ValueError("dimension values must be a non-empty mapping")
        for key, value in self.values.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError("value names must be non-empty strings")
            if isinstance(value, float) and not math.isfinite(value):
                raise ValueError(f"{key} must be finite")
            if not isinstance(value, (str, int, float, bool)) and value is not None:
                raise ValueError(f"{key} must be a JSON scalar")
        if not isinstance(self.units, Mapping):
            raise ValueError("units must be a mapping")
        for key, unit in self.units.items():
            if key not in self.values or not isinstance(unit, str) or not unit.strip():
                raise ValueError("each unit must name an existing value and be non-empty")


@dataclass(frozen=True)
class Relation:
    source: str
    target: str
    relation_kind: str
    status: str
    evidence_refs: tuple[str, ...] = ()

    def validate(self, dimension_ids: set[str]) -> None:
        if self.source not in dimension_ids or self.target not in dimension_ids:
            raise ValueError("relation endpoints must exist in the snapshot")
        if self.source == self.target:
            raise ValueError("self-relations require an explicit meta-observation, not a dimension edge")
        if not isinstance(self.relation_kind, str) or not self.relation_kind.strip():
            raise ValueError("relation_kind is required")
        if self.status not in RELATION_STATUS:
            raise ValueError("invalid relation status")
        if not isinstance(self.evidence_refs, tuple):
            raise ValueError("evidence_refs must be a tuple")
        if any(not isinstance(ref, str) or not ref.strip() for ref in self.evidence_refs):
            raise ValueError("evidence references must be non-empty strings")
        if self.status == "supported" and not self.evidence_refs:
            raise ValueError("supported relations require evidence references")


@dataclass(frozen=True)
class MetaObservation:
    observer_id: str
    method: str
    assumptions: tuple[str, ...]
    limitations: tuple[str, ...]
    observed_model_digest: str
    observer_model: Mapping[str, Any]
    created_at: str

    def validate(self, expected_digest: str) -> None:
        for name, value in (("observer_id", self.observer_id), ("method", self.method)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        _timestamp(self.created_at)
        if not self.assumptions or any(not isinstance(x, str) or not x.strip() for x in self.assumptions):
            raise ValueError("explicit assumptions are required")
        if not self.limitations or any(not isinstance(x, str) or not x.strip() for x in self.limitations):
            raise ValueError("explicit limitations are required")
        if self.observed_model_digest != expected_digest:
            raise ValueError("meta-observation does not reference this model snapshot")
        if not isinstance(self.observer_model, Mapping) or not self.observer_model:
            raise ValueError("observer_model is required for third-order observation")


@dataclass(frozen=True)
class ModelSnapshot:
    snapshot_id: str
    dimensions: tuple[DimensionState, ...]
    relations: tuple[Relation, ...]
    meta_observation: MetaObservation | None = None

    def validate(self) -> None:
        if not isinstance(self.snapshot_id, str) or not self.snapshot_id.strip():
            raise ValueError("snapshot_id is required")
        if not self.dimensions:
            raise ValueError("at least one dimension is required")
        ids = [item.dimension_id for item in self.dimensions]
        if len(ids) != len(set(ids)):
            raise ValueError("dimension identifiers must be unique")
        for item in self.dimensions:
            item.validate()
        known = set(ids)
        seen_edges: set[tuple[str, str, str]] = set()
        for relation in self.relations:
            relation.validate(known)
            key = (relation.source, relation.target, relation.relation_kind)
            if key in seen_edges:
                raise ValueError("duplicate relation")
            seen_edges.add(key)


def model_digest(snapshot: ModelSnapshot) -> str:
    """Hash only the declared state and relations, excluding meta-observation."""
    payload = {
        "snapshot_id": snapshot.snapshot_id,
        "dimensions": [asdict(item) for item in snapshot.dimensions],
        "relations": [asdict(item) for item in snapshot.relations],
    }
    return _canonical_hash(payload)


def create_meta_observation(
    snapshot: ModelSnapshot, *, observer_id: str, method: str,
    assumptions: tuple[str, ...], limitations: tuple[str, ...],
    observer_model: Mapping[str, Any], created_at: str,
) -> MetaObservation:
    snapshot.validate()
    return MetaObservation(
        observer_id=observer_id,
        method=method,
        assumptions=assumptions,
        limitations=limitations,
        observed_model_digest=model_digest(snapshot),
        observer_model=observer_model,
        created_at=created_at,
    )


def analyze_model(snapshot: ModelSnapshot) -> dict[str, Any]:
    """Return graph coverage and explicit third-order readiness diagnostics.

    Connectivity and density use unique undirected endpoint pairs. Relation
    records remain directional and individually countable in relation_count.
    """
    snapshot.validate()
    ids = {item.dimension_id for item in snapshot.dimensions}
    adjacency = {item: set() for item in ids}
    active_pairs: set[tuple[str, str]] = set()
    active_relations = 0
    for relation in snapshot.relations:
        if relation.status != "rejected":
            adjacency[relation.source].add(relation.target)
            adjacency[relation.target].add(relation.source)
            active_pairs.add(tuple(sorted((relation.source, relation.target))))
            active_relations += 1

    components: list[list[str]] = []
    unseen = set(ids)
    while unseen:
        root = min(unseen)
        stack = [root]
        component: set[str] = set()
        while stack:
            node = stack.pop()
            if node in component:
                continue
            component.add(node)
            stack.extend(adjacency[node] - component)
        unseen -= component
        components.append(sorted(component))

    possible_edges = len(ids) * (len(ids) - 1) // 2
    coverage = len(active_pairs) / possible_edges if possible_edges else 0.0
    digest = model_digest(snapshot)
    third_order = False
    if snapshot.meta_observation is not None:
        snapshot.meta_observation.validate(digest)
        third_order = True

    warnings: list[str] = []
    missing = sorted(DIMENSIONS - ids)
    if missing:
        warnings.append("missing_dimensions:" + ",".join(missing))
    if len(components) > 1:
        warnings.append("relation_graph_is_disconnected")
    if not third_order:
        warnings.append("third_order_meta_observation_missing")
    if not any(item.provenance == "observed" for item in snapshot.dimensions):
        warnings.append("no_observed_dimension_data")

    return {
        "snapshot_id": snapshot.snapshot_id,
        "model_digest": digest,
        "dimension_count": len(ids),
        "relation_count": len(snapshot.relations),
        "active_relation_count": active_relations,
        "active_undirected_edge_count": len(active_pairs),
        "possible_undirected_edge_count": possible_edges,
        "undirected_edge_density": coverage,
        "connected_components": components,
        "isolated_dimensions": sorted(node for node, links in adjacency.items() if not links),
        "missing_dimensions": missing,
        "third_order_observed": third_order,
        "operational_consciousness_claim": False,
        "warnings": warnings,
        "status": "REVIEW" if warnings else "STRUCTURALLY_COHERENT",
    }


def compare_snapshots(previous: ModelSnapshot, current: ModelSnapshot) -> dict[str, Any]:
    """Describe state/graph changes; does not infer causality or improvement."""
    previous.validate()
    current.validate()
    before = {item.dimension_id: item for item in previous.dimensions}
    after = {item.dimension_id: item for item in current.dimensions}
    changed = sorted(
        key for key in before.keys() & after.keys()
        if _canonical_hash(asdict(before[key])) != _canonical_hash(asdict(after[key]))
    )
    added = sorted(after.keys() - before.keys())
    removed = sorted(before.keys() - after.keys())
    old_edges = {(r.source, r.target, r.relation_kind, r.status) for r in previous.relations}
    new_edges = {(r.source, r.target, r.relation_kind, r.status) for r in current.relations}
    return {
        "previous_snapshot": previous.snapshot_id,
        "current_snapshot": current.snapshot_id,
        "changed_dimensions": changed,
        "added_dimensions": added,
        "removed_dimensions": removed,
        "added_relations": sorted(new_edges - old_edges),
        "removed_relations": sorted(old_edges - new_edges),
        "causality_inferred": False,
        "improvement_claimed": False,
    }
