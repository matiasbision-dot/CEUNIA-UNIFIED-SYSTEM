"""Typed, proposal-only bridge between CEUNIA Idea Engine and Living Graph.

The module is deterministic and local. It never mutates the graph, promotes a
proposal to an accepted edge, executes a task, or treats heuristic confidence
as a calibrated probability.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from itertools import combinations
from typing import Any, Mapping, Sequence

GRAPH_SCHEMA = "ceunia.living-graph.v1"
EVENT_SCHEMA = "ceunia.graph-event.v1"
SHA40 = re.compile(r"^[0-9a-f]{40}$")


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _sha256(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _tags(node: Mapping[str, Any]) -> frozenset[str]:
    raw = node.get("tags", [])
    if not isinstance(raw, (list, tuple)):
        raise ValueError("node tags must be a list")
    return frozenset(str(tag).strip().casefold() for tag in raw if str(tag).strip())


def jaccard_affinity(left: Mapping[str, Any], right: Mapping[str, Any]) -> float:
    a, b = _tags(left), _tags(right)
    return len(a & b) / len(a | b) if a | b else 0.0


def _evidence_strength(node: Mapping[str, Any]) -> float:
    # Ordinal maturity proxy, not a truth score.
    return {
        "unknown": 0.0,
        "proposed": 0.1,
        "candidate": 0.35,
        "documented": 0.55,
        "reproducible": 0.8,
        "independently_verified": 1.0,
    }.get(str(node.get("evidence_level", "unknown")), 0.0)


def _source_coverage(node: Mapping[str, Any]) -> float:
    refs = node.get("source_refs", [])
    if not isinstance(refs, (list, tuple)):
        return 0.0
    return 1.0 if any(isinstance(ref, str) and ref.strip() for ref in refs) else 0.0


@dataclass(frozen=True)
class IdeaProposal:
    proposal_id: str
    source_node_id: str
    target_node_id: str
    title: str
    rationale: str
    affinity: float
    complementarity: float
    novelty: float
    evidence_support: float
    cross_domain: float
    baseline_jaccard_score: float
    meta_score: float
    heuristic_confidence: float
    evidence_refs: tuple[str, ...]
    status: str = "proposed"
    point_albedrio: str = "REVIEW_REQUIRED"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _pair_key(a: str, b: str) -> tuple[str, str]:
    return tuple(sorted((a, b)))


def generate_proposals(
    graph: Mapping[str, Any],
    *,
    top_k: int = 20,
    min_meta_score: float = 0.0,
) -> list[IdeaProposal]:
    """Rank candidate node pairs without changing graph state."""
    if graph.get("schema_version") != GRAPH_SCHEMA:
        raise ValueError("unsupported_living_graph_schema")
    nodes = graph.get("nodes")
    edges = graph.get("edges")
    if not isinstance(nodes, list) or not isinstance(edges, list):
        raise ValueError("graph_nodes_and_edges_must_be_lists")
    if top_k < 1:
        raise ValueError("top_k_must_be_positive")

    by_id: dict[str, Mapping[str, Any]] = {}
    for node in nodes:
        if not isinstance(node, Mapping) or not node.get("id"):
            raise ValueError("invalid_graph_node")
        if node["id"] in by_id:
            raise ValueError("duplicate_graph_node_id")
        by_id[str(node["id"])] = node

    existing = {
        _pair_key(str(edge.get("source")), str(edge.get("target")))
        for edge in edges if isinstance(edge, Mapping)
    }
    eligible = [
        node for node in nodes
        if node.get("type") != "domain"
        and node.get("status") not in {"archived", "disputed"}
    ]

    proposals: list[IdeaProposal] = []
    for left, right in combinations(eligible, 2):
        left_id, right_id = str(left["id"]), str(right["id"])
        if _pair_key(left_id, right_id) in existing:
            continue

        affinity = jaccard_affinity(left, right)
        complementarity = 1.0 - affinity
        cross_domain = float(left.get("domain") != right.get("domain"))
        evidence = (_evidence_strength(left) + _evidence_strength(right)) / 2.0
        source_coverage = (_source_coverage(left) + _source_coverage(right)) / 2.0
        novelty = 1.0
        # Transparent multi-criteria score. Weights are fixed policy, not learned.
        meta_score = (
            0.35 * affinity
            + 0.15 * complementarity
            + 0.15 * cross_domain
            + 0.20 * evidence
            + 0.15 * source_coverage
        )
        if meta_score < min_meta_score:
            continue

        confidence = min(
            0.65,
            0.15 + 0.15 * affinity + 0.15 * evidence
            + 0.10 * source_coverage + 0.10 * cross_domain,
        )
        refs = tuple(sorted({
            str(ref)
            for node in (left, right)
            for ref in node.get("source_refs", [])
            if isinstance(ref, str) and ref.strip()
        }))
        title = f"Hipótesis: {left.get('title', left_id)} + {right.get('title', right_id)}"
        rationale = (
            f"Propuesta heurística: afinidad={affinity:.3f}, "
            f"complementariedad={complementarity:.3f}, evidencia={evidence:.3f}, "
            f"cobertura_fuentes={source_coverage:.3f}, "
            f"complementariedad_dominio={cross_domain:.0f}. "
            "Requiere revisión humana y evidencia independiente."
        )
        identity = {
            "graph_id": graph.get("graph_id"),
            "nodes": [left_id, right_id],
            "title": title,
            "rationale": rationale,
        }
        proposals.append(IdeaProposal(
            proposal_id="idea-proposal-" + _sha256(identity)[:16],
            source_node_id=left_id,
            target_node_id=right_id,
            title=title,
            rationale=rationale,
            affinity=round(affinity, 6),
            complementarity=round(complementarity, 6),
            novelty=novelty,
            evidence_support=round(evidence, 6),
            cross_domain=cross_domain,
            baseline_jaccard_score=round(affinity, 6),
            meta_score=round(meta_score, 6),
            heuristic_confidence=round(confidence, 6),
            evidence_refs=refs,
        ))
    return sorted(
        proposals,
        key=lambda item: (-item.meta_score, -item.baseline_jaccard_score, item.proposal_id),
    )[:top_k]


@dataclass(frozen=True)
class GraphEvent:
    event_id: str
    event_type: str
    graph_id: str
    node_ids: tuple[str, ...]
    edge_ids: tuple[str, ...]
    cer_event_id: str | None
    source_commit: str
    payload: Mapping[str, Any]
    event_hash: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_proposal_event(
    graph: Mapping[str, Any],
    proposal: IdeaProposal,
    *,
    source_commit: str,
    cer_event_id: str | None = None,
) -> GraphEvent:
    """Create a typed proposal event referencing existing graph IDs only."""
    if graph.get("schema_version") != GRAPH_SCHEMA:
        raise ValueError("unsupported_living_graph_schema")
    if not SHA40.fullmatch(source_commit):
        raise ValueError("source_commit_must_be_full_git_sha")
    if cer_event_id is not None and not cer_event_id.strip():
        raise ValueError("cer_event_id_must_be_nonempty_when_supplied")

    node_ids = {str(node.get("id")) for node in graph.get("nodes", [])}
    if proposal.source_node_id not in node_ids or proposal.target_node_id not in node_ids:
        raise ValueError("proposal_references_unknown_graph_node")

    payload = {
        "proposal": proposal.to_dict(),
        "promotion": "NOT_APPLIED",
        "execution_authorized": False,
        "requires_human_review": True,
    }
    identity = {
        "schema": EVENT_SCHEMA,
        "event_type": "idea.proposal.created",
        "graph_id": graph.get("graph_id"),
        "node_ids": sorted([proposal.source_node_id, proposal.target_node_id]),
        "edge_ids": [],
        "cer_event_id": cer_event_id,
        "source_commit": source_commit,
        "payload": payload,
    }
    digest = _sha256(identity)
    return GraphEvent(
        event_id="graph-event-" + digest[:16],
        event_type="idea.proposal.created",
        graph_id=str(graph.get("graph_id", "")),
        node_ids=tuple(sorted([proposal.source_node_id, proposal.target_node_id])),
        edge_ids=(),
        cer_event_id=cer_event_id,
        source_commit=source_commit,
        payload=payload,
        event_hash=digest,
    )


def validate_graph_event(event: Mapping[str, Any], graph: Mapping[str, Any]) -> bool:
    """Validate event schema, referential integrity and non-promotion guarantees."""
    try:
        if event.get("event_type") != "idea.proposal.created":
            return False
        if event.get("graph_id") != graph.get("graph_id"):
            return False
        if not SHA40.fullmatch(str(event.get("source_commit", ""))):
            return False
        node_ids = {str(node.get("id")) for node in graph.get("nodes", [])}
        if not set(event.get("node_ids", [])).issubset(node_ids):
            return False
        payload = event.get("payload", {})
        if payload.get("promotion") != "NOT_APPLIED":
            return False
        if payload.get("execution_authorized") is not False:
            return False
        if payload.get("requires_human_review") is not True:
            return False
        identity = {
            "schema": EVENT_SCHEMA,
            "event_type": event["event_type"],
            "graph_id": event["graph_id"],
            "node_ids": sorted(event.get("node_ids", [])),
            "edge_ids": list(event.get("edge_ids", [])),
            "cer_event_id": event.get("cer_event_id"),
            "source_commit": event["source_commit"],
            "payload": payload,
        }
        return event.get("event_hash") == _sha256(identity)
    except (AttributeError, KeyError, TypeError, ValueError):
        return False


def compare_rankings(
    proposals: Sequence[IdeaProposal],
    *,
    expected_pairs: set[tuple[str, str]],
    k: int = 3,
) -> dict[str, Any]:
    """Compare tag-Jaccard baseline with multi-criteria ranking on fixed labels."""
    if k < 1:
        raise ValueError("k_must_be_positive")
    baseline = sorted(
        proposals,
        key=lambda item: (-item.baseline_jaccard_score, item.proposal_id),
    )[:k]
    meta = list(proposals[:k])

    def pair(item: IdeaProposal) -> tuple[str, str]:
        return _pair_key(item.source_node_id, item.target_node_id)

    baseline_hits = sum(pair(item) in expected_pairs for item in baseline)
    meta_hits = sum(pair(item) in expected_pairs for item in meta)
    denom = min(k, len(expected_pairs)) or 1
    return {
        "baseline_method": "tag_jaccard_only",
        "meta_method": "weighted_affinity_complementarity_evidence_novelty_domain",
        "k": k,
        "candidate_count": len(proposals),
        "baseline_precision_at_k": round(baseline_hits / max(len(baseline), 1), 6),
        "meta_precision_at_k": round(meta_hits / max(len(meta), 1), 6),
        "baseline_recall_at_k": round(baseline_hits / denom, 6),
        "meta_recall_at_k": round(meta_hits / denom, 6),
        "expected_pairs": [list(pair) for pair in sorted(expected_pairs)],
        "baseline_top_pairs": [list(pair(item)) for item in baseline],
        "meta_top_pairs": [list(pair(item)) for item in meta],
        "interpretation": (
            "Synthetic fixture comparison only; not an estimate of production quality "
            "or calibrated predictive performance."
        ),
    }
