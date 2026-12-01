"""CEUNIA Ω10 preregistered paired-condition evaluation.

Computes descriptive paired comparisons only. It does not infer causality,
subjective consciousness, commercial value, or authorize autonomy changes.
"""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping, Sequence

CONDITIONS = (
    "HUMAN_ONLY",
    "AI_ONLY",
    "HUMAN_AI",
    "HUMAN_AI_ENVIRONMENT",
)
HUMAN_CONDITIONS = {"HUMAN_ONLY", "HUMAN_AI", "HUMAN_AI_ENVIRONMENT"}
DIRECTIONS = {"minimize", "maximize"}


@dataclass(frozen=True)
class Omega10Protocol:
    protocol_id: str
    preregistered_at: datetime
    first_observation_at: datetime
    task_definition: str
    primary_metric: str
    metric_direction: str
    minimum_blocks: int
    assignment_method: str
    randomization_recorded: bool
    environment_version: str
    analysis_plan: str
    consent_for_human_participation: bool
    privacy_plan: str
    stopping_rule: str

    def __post_init__(self):
        for name in (
            "protocol_id", "task_definition", "primary_metric", "assignment_method",
            "environment_version", "analysis_plan", "privacy_plan", "stopping_rule",
        ):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_required")
        for name in ("preregistered_at", "first_observation_at"):
            value = getattr(self, name)
            if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
                raise ValueError(f"{name}_must_be_timezone_aware")
        if self.preregistered_at > self.first_observation_at:
            raise ValueError("protocol_must_be_preregistered_before_observation")
        if self.metric_direction not in DIRECTIONS:
            raise ValueError("metric_direction_must_be_minimize_or_maximize")
        if isinstance(self.minimum_blocks, bool) or not isinstance(self.minimum_blocks, int) or self.minimum_blocks < 30:
            raise ValueError("minimum_blocks_must_be_at_least_30")
        if not isinstance(self.randomization_recorded, bool) or not self.randomization_recorded:
            raise ValueError("randomization_or_assignment_order_must_be_recorded")
        if not isinstance(self.consent_for_human_participation, bool):
            raise ValueError("human_consent_must_be_boolean")


def evaluate_paired_conditions(
    protocol: Omega10Protocol,
    blocks: Sequence[Mapping[str, Any]],
    *,
    data_kind: str,
    data_hashes: Sequence[str],
) -> dict[str, Any]:
    """Evaluate matched blocks; all arms must share a block/task context."""
    if data_kind not in {"synthetic", "human_pilot"}:
        raise ValueError("data_kind_must_be_synthetic_or_human_pilot")
    if data_kind == "human_pilot" and not protocol.consent_for_human_participation:
        raise ValueError("human_participation_requires_prior_consent")
    if not isinstance(data_hashes, (list, tuple)) or not data_hashes:
        raise ValueError("data_hashes_required_for_traceability")
    for digest in data_hashes:
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest.lower()):
            raise ValueError("data_hashes_must_be_sha256_hex")
    if len(blocks) < protocol.minimum_blocks:
        raise ValueError("insufficient_matched_blocks")

    seen = set()
    values = {condition: [] for condition in CONDITIONS}
    paired = {condition: [] for condition in CONDITIONS if condition != "HUMAN_ONLY"}
    for block in blocks:
        if not isinstance(block, Mapping):
            raise ValueError("each_block_must_be_a_mapping")
        block_id = block.get("block_id")
        outcomes = block.get("outcomes")
        if not isinstance(block_id, str) or not block_id.strip() or block_id in seen:
            raise ValueError("block_id_missing_or_duplicated")
        seen.add(block_id)
        if not isinstance(outcomes, Mapping) or set(outcomes) != set(CONDITIONS):
            raise ValueError("each_block_must_contain_exactly_the_four_conditions")
        normalized = {}
        for condition in CONDITIONS:
            value = outcomes[condition]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError("outcomes_must_be_finite_numeric_values")
            normalized[condition] = float(value)
            values[condition].append(float(value))
        for condition in paired:
            delta = normalized[condition] - normalized["HUMAN_ONLY"]
            paired[condition].append(delta if protocol.metric_direction == "minimize" else -delta)

    summaries = {
        condition: {
            "mean": statistics.mean(samples),
            "sample_sd": statistics.stdev(samples) if len(samples) > 1 else 0.0,
            "n": len(samples),
        }
        for condition, samples in values.items()
    }
    comparisons = {}
    for condition, deltas in paired.items():
        mean_delta = statistics.mean(deltas)
        se = statistics.stdev(deltas) / math.sqrt(len(deltas)) if len(deltas) > 1 else 0.0
        comparisons[f"{condition}_vs_HUMAN_ONLY"] = {
            "mean_improvement": mean_delta,
            "approx_95_ci": [mean_delta - 1.96 * se, mean_delta + 1.96 * se],
            "paired_n": len(deltas),
            "interpretation": "positive_favors_comparison_condition",
        }

    return {
        "schema": "CEUNIA-OMEGA10-RESULT-1.0",
        "protocol_id": protocol.protocol_id,
        "data_kind": data_kind,
        "status": "DESCRIPTIVE_ONLY",
        "blocks": len(blocks),
        "condition_summaries": summaries,
        "paired_comparisons_vs_human_only": comparisons,
        "data_hashes": [item.lower() for item in data_hashes],
        "preregistered_before_observation": True,
        "randomization_recorded": protocol.randomization_recorded,
        "consent_for_human_participation": protocol.consent_for_human_participation,
        "causal_claim_permitted": False,
        "autonomy_change_permitted": False,
        "subjective_consciousness_assessed": False,
        "limitations": [
            "Los resultados son descriptivos y no prueban causalidad.",
            "El intervalo normal aproximado no sustituye un análisis confirmatorio preregistrado.",
            "La condición humano–IA–entorno requiere documentar el entorno y su versión.",
            "No se infiere conciencia subjetiva, valor comercial ni autonomía.",
            "Un resultado favorable solo puede motivar revisión humana y replicación independiente.",
        ],
    }
