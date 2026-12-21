"""Append-only episodic memory and bounded, feedback-gated policy learning.

This module learns ranking policy parameters from explicitly labeled outcomes.
It does not train foundation-model weights, invent labels, or execute proposals.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

FEATURES = ("affinity", "complementarity", "evidence_support", "cross_domain", "source_coverage")
MEMORY_SCHEMA = "ceunia.recursive-living-memory.v1"
POLICY_SCHEMA = "ceunia.idea-ranking-policy.v1"
LABELS = {"useful", "not_useful", "unknown"}


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _hash(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()

def _validate_memory(memory: Mapping[str, Any]) -> None:
    if memory.get("schema") != MEMORY_SCHEMA or not isinstance(memory.get("episodes"), list):
        raise ValueError("invalid_recursive_memory")
    expected = _hash({k: v for k, v in memory.items() if k != "memory_hash"})
    if memory.get("memory_hash") != expected:
        raise ValueError("memory_integrity_check_failed")




def _utc(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp_required")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp_must_include_timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def initial_policy() -> dict[str, Any]:
    weights = {
        "affinity": 0.35,
        "complementarity": 0.15,
        "evidence_support": 0.20,
        "cross_domain": 0.15,
        "source_coverage": 0.15,
    }
    policy = {"schema": POLICY_SCHEMA, "version": 1, "weights": weights,
              "training_examples": 0, "training_method": "bounded_pairwise_perceptron",
              "human_feedback_required": True}
    policy["policy_hash"] = _hash(policy)
    return policy


def _features(proposal: Mapping[str, Any]) -> dict[str, float]:
    return {
        "affinity": float(proposal.get("affinity", 0.0)),
        "complementarity": float(proposal.get("complementarity", 0.0)),
        "evidence_support": float(proposal.get("evidence_support", 0.0)),
        "cross_domain": float(proposal.get("cross_domain", 0.0)),
        "source_coverage": float(bool(proposal.get("evidence_refs"))),
    }


def observe_observation(cycle: Mapping[str, Any]) -> dict[str, Any]:
    """Create a recursive meta-observation of how a cycle observed its graph."""
    if cycle.get("schema") != "ceunia.temporal-opportunity-cycle.v1":
        raise ValueError("unsupported_temporal_cycle_schema")
    proposals = cycle.get("future", [])
    if not isinstance(proposals, list):
        raise ValueError("cycle_future_must_be_list")
    present = cycle.get("present", {})
    past = cycle.get("past", {})
    observation = {
        "observed_cycle_id": cycle.get("cycle_id"),
        "observed_cycle_hash": cycle.get("cycle_sha256"),
        "observation_method": "idea_engine_multi_criteria_ranking",
        "observation_scope": {
            "node_count": int(present.get("node_count", 0)),
            "accepted_edge_count": int(present.get("accepted_edge_count", 0)),
            "candidate_count": len(proposals),
        },
        "observer_state": {
            "source_commit": past.get("source_commit"),
            "policy_version": 1,
            "limitations": [
                "heuristic_scores_not_calibrated_probabilities",
                "snapshot_only_not_live_stream",
                "candidate_generation_may_omit_relevant_hypotheses",
            ],
        },
        "self_observation": {
            "what_was_ranked": "unconnected_eligible_node_pairs",
            "what_was_not_observed": [
                "unrecorded_external_events",
                "missing_or_unlinked_evidence",
                "human_context_absent_from_snapshot",
            ],
            "selection_effect": "ranking_is_conditional_on_snapshot_and_candidate_generator",
        },
    }
    observation["observation_hash"] = _hash(observation)
    return observation


def append_episode(
    memory: Mapping[str, Any] | None,
    cycle: Mapping[str, Any],
    *,
    observed_at_utc: str,
) -> dict[str, Any]:
    """Return a new append-only memory value; never mutate input memory or cycle."""
    observed = _utc(observed_at_utc)
    if memory is None:
        current = {"schema": MEMORY_SCHEMA, "episodes": []}
    else:
        _validate_memory(memory)
        current = json.loads(_canonical(memory))
    observation = observe_observation(cycle)
    episode = {
        "episode_id": "episode-" + _hash({
            "cycle_id": cycle.get("cycle_id"),
            "observed_at_utc": observed,
            "observation_hash": observation["observation_hash"],
        })[:20],
        "observed_at_utc": observed,
        "cycle_id": cycle.get("cycle_id"),
        "cycle_hash": cycle.get("cycle_sha256"),
        "snapshot_hash": cycle.get("past", {}).get("snapshot_sha256"),
        "observation": observation,
        "proposal_ids": [p.get("proposal_id") for p in cycle.get("future", []) if p.get("proposal_id")],
        "proposals": [dict(p) for p in cycle.get("future", [])],
        "feedback": {},
    }
    if any(item.get("episode_id") == episode["episode_id"] for item in current["episodes"]):
        raise ValueError("duplicate_episode")
    result = {"schema": MEMORY_SCHEMA, "episodes": [*current["episodes"], episode]}
    result["memory_hash"] = _hash(result)
    return result


def record_feedback(
    memory: Mapping[str, Any],
    *,
    episode_id: str,
    labels: Mapping[str, str],
    reviewed_at_utc: str,
    reviewer: str,
) -> dict[str, Any]:
    """Attach explicit human labels to one episode, returning a new memory value."""
    reviewed = _utc(reviewed_at_utc)
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("reviewer_required")
    _validate_memory(memory)
    result = json.loads(_canonical(memory))
    episode = next((item for item in result.get("episodes", []) if item.get("episode_id") == episode_id), None)
    if episode is None:
        raise ValueError("episode_not_found")
    # Labels are bound to proposal IDs retained in the immutable episode snapshot.
    allowed = set(episode.get("proposal_ids", []))
    if not allowed:
        raise ValueError("episode_has_no_labelable_proposal_ids")
    if episode.get("feedback"):
        raise ValueError("feedback_already_recorded")
    if set(labels) - allowed:
        raise ValueError("feedback_references_unknown_proposal")
    if any(label not in LABELS for label in labels.values()):
        raise ValueError("invalid_feedback_label")
    episode["feedback"] = {
        "labels": dict(sorted(labels.items())),
        "reviewed_at_utc": reviewed,
        "reviewer": reviewer.strip(),
        "source": "explicit_human_review",
    }
    result.pop("memory_hash", None)
    result["memory_hash"] = _hash(result)
    return result


def train_ranking_policy(
    policy: Mapping[str, Any],
    episodes: Sequence[Mapping[str, Any]],
    *,
    learning_rate: float = 0.05,
    min_each_class: int = 2,
) -> dict[str, Any]:
    """Bounded deterministic pairwise ranking update from human-labeled episodes.

    A positive/negative pair moves weights toward features distinguishing the
    human-marked useful candidate. Unknown and unlabeled examples are ignored.
    """
    if not 0 < learning_rate <= 0.2:
        raise ValueError("learning_rate_out_of_bounds")
    if min_each_class < 1:
        raise ValueError("min_each_class_must_be_positive")
    if policy.get("schema") != POLICY_SCHEMA:
        raise ValueError("unsupported_policy_schema")
    positives, negatives = [], []
    for episode in episodes:
        labels = episode.get("feedback", {}).get("labels", {})
        proposals = episode.get("proposals", [])
        for proposal in proposals:
            label = labels.get(proposal.get("proposal_id"))
            if label == "useful":
                positives.append(_features(proposal))
            elif label == "not_useful":
                negatives.append(_features(proposal))
    if len(positives) < min_each_class or len(negatives) < min_each_class:
        result = dict(policy)
        result["training_status"] = "INSUFFICIENT_LABELED_EVIDENCE"
        result["required_per_class"] = min_each_class
        result["available"] = {"useful": len(positives), "not_useful": len(negatives)}
        return result

    weights = {key: float(policy["weights"][key]) for key in FEATURES}
    updates = 0
    for positive in positives:
        for negative in negatives:
            delta = {key: positive[key] - negative[key] for key in FEATURES}
            margin = sum(weights[key] * delta[key] for key in FEATURES)
            if margin < 1.0:
                for key in FEATURES:
                    weights[key] += learning_rate * delta[key]
                weights = {key: min(1.0, max(0.0, value)) for key, value in weights.items()}
                total = sum(weights.values())
                if total:
                    weights = {key: value / total for key, value in weights.items()}
                updates += 1
    result = {
        "schema": POLICY_SCHEMA,
        "version": int(policy.get("version", 1)) + (1 if updates else 0),
        "weights": {key: round(weights[key], 8) for key in FEATURES},
        "training_examples": int(policy.get("training_examples", 0)) + len(positives) + len(negatives),
        "training_method": "bounded_pairwise_perceptron",
        "human_feedback_required": True,
        "training_status": "UPDATED" if updates else "NO_UPDATE_REQUIRED",
        "updates": updates,
        "learning_rate": learning_rate,
        "policy_hash": "",
    }
    result["policy_hash"] = _hash({key: value for key, value in result.items() if key != "policy_hash"})
    return result
