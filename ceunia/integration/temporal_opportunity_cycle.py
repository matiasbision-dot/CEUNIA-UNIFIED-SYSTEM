"""Reproducible past-present-future cycle for Living Graph exports.

This is an offline snapshot workflow. It does not claim live synchronization,
predict the future, mutate graph state, or promote proposals to accepted facts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from ceunia.integration.idea_engine_graph_adapter import (
    GRAPH_SCHEMA,
    build_proposal_event,
    generate_proposals,
    validate_graph_event,
)

SHA40 = re.compile(r"^[0-9a-f]{40}$")
CYCLE_SCHEMA = "ceunia.temporal-opportunity-cycle.v1"


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _sha256(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _parse_aware(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError(f"{field}_must_be_iso8601") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_must_include_timezone")
    return parsed.astimezone(timezone.utc)


def build_temporal_opportunity_cycle(
    graph: Mapping[str, Any],
    *,
    source_commit: str,
    observed_at_utc: str,
    top_k: int = 20,
) -> dict[str, Any]:
    """Build a deterministic temporal envelope from one exported graph snapshot.

    The observation timestamp is supplied by the caller, not silently inferred.
    The source graph is never mutated.
    """
    if graph.get("schema_version") != GRAPH_SCHEMA:
        raise ValueError("unsupported_living_graph_schema")
    if not SHA40.fullmatch(source_commit):
        raise ValueError("source_commit_must_be_full_git_sha")
    observed = _parse_aware(observed_at_utc, "observed_at_utc")
    source_updated_raw = graph.get("updated_at")
    source_updated = _parse_aware(source_updated_raw, "source_updated_at") if source_updated_raw else None
    if source_updated and source_updated > observed:
        raise ValueError("source_snapshot_is_newer_than_observation")
    if top_k < 1:
        raise ValueError("top_k_must_be_positive")

    snapshot_hash = _sha256(graph)
    proposals = generate_proposals(graph, top_k=top_k)
    events = [
        build_proposal_event(graph, proposal, source_commit=source_commit).to_dict()
        for proposal in proposals
    ]
    if not all(validate_graph_event(event, graph) for event in events):
        raise ValueError("generated_event_failed_integrity_validation")

    past = {
        "source_updated_at_utc": source_updated.isoformat().replace("+00:00", "Z") if source_updated else None,
        "snapshot_sha256": snapshot_hash,
        "source_commit": source_commit,
        "interpretation": "Historical anchor declared by the exported snapshot; not independently trusted time.",
    }
    present = {
        "observed_at_utc": observed.isoformat().replace("+00:00", "Z"),
        "graph_id": graph.get("graph_id"),
        "node_count": len(graph.get("nodes", [])),
        "accepted_edge_count": sum(1 for edge in graph.get("edges", []) if edge.get("status") == "accepted"),
    }
    future = [
        {
            "proposal_id": item.proposal_id,
            "source_node_id": item.source_node_id,
            "target_node_id": item.target_node_id,
            "title": item.title,
            "rationale": item.rationale,
            "affinity": item.affinity,
            "complementarity": item.complementarity,
            "evidence_support": item.evidence_support,
            "cross_domain": item.cross_domain,
            "meta_score": item.meta_score,
            "heuristic_confidence": item.heuristic_confidence,
            "evidence_refs": list(item.evidence_refs),
            "status": item.status,
            "point_albedrio": item.point_albedrio,
            "execution_authorized": False,
        }
        for item in proposals
    ]
    identity = {
        "schema": CYCLE_SCHEMA,
        "past": past,
        "present": present,
        "future": future,
        "events": events,
    }
    return {
        **identity,
        "cycle_id": "temporal-cycle-" + _sha256(identity)[:20],
        "cycle_sha256": _sha256(identity),
        "governance": {
            "graph_mutated": False,
            "proposals_promoted": False,
            "external_actions_executed": False,
            "human_review_required": True,
            "future_is": "ranked_hypotheses_not_predictions_or_facts",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a CEUNIA temporal opportunity cycle from a Living Graph JSON export.")
    parser.add_argument("--input", required=True, help="Living Graph JSON export")
    parser.add_argument("--output", required=True, help="New output JSON path")
    parser.add_argument("--source-commit", required=True, help="Full 40-character Git commit SHA")
    parser.add_argument("--observed-at-utc", required=True, help="Explicit ISO-8601 timestamp with timezone")
    parser.add_argument("--top-k", type=int, default=20)
    args = parser.parse_args()

    source = Path(args.input)
    destination = Path(args.output)
    if source.resolve() == destination.resolve():
        parser.error("input and output must be different files")
    if destination.exists():
        parser.error("output already exists; choose a new path to preserve prior cycles")
    graph = json.loads(source.read_text(encoding="utf-8"))
    report = build_temporal_opportunity_cycle(
        graph,
        source_commit=args.source_commit,
        observed_at_utc=args.observed_at_utc,
        top_k=args.top_k,
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "cycle_id": report["cycle_id"],
        "cycle_sha256": report["cycle_sha256"],
        "proposals": len(report["future"]),
        "output": str(destination),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
