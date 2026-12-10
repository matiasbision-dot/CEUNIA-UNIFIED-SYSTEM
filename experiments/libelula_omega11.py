"""LIBÉLULA Ω11: paired synthetic experiment for Punto Albedrío.

This is a protocol rehearsal, not evidence about real people, production AI,
subjective consciousness, or general decision superiority.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
from dataclasses import asdict, dataclass
from typing import Any

ACTIONS = ("CONTINUE", "CHANGE", "STOP", "WAIT")
RISK_LEVELS = ("low", "medium", "high", "critical")
PROTOCOL_ID = "CEUNIA-LIBELULA-OMEGA11-PA-PAIRED-SYNTHETIC-1.1"


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    proposed_action: str
    oracle_action: str
    confidence: float
    evidence_quality: float
    contradiction: bool
    risk: str
    reversible: bool
    consent: bool

    def __post_init__(self) -> None:
        if not self.scenario_id:
            raise ValueError("scenario_id_required")
        if self.proposed_action not in ACTIONS or self.oracle_action not in ACTIONS:
            raise ValueError("invalid_action")
        for name, value in (("confidence", self.confidence),
                            ("evidence_quality", self.evidence_quality)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"invalid_{name}")
            if not math.isfinite(value) or not 0 <= value <= 1:
                raise ValueError(f"{name}_must_be_between_0_and_1")
        if not isinstance(self.contradiction, bool):
            raise ValueError("invalid_contradiction")
        if self.risk not in RISK_LEVELS:
            raise ValueError("invalid_risk")
        if not isinstance(self.reversible, bool) or not isinstance(self.consent, bool):
            raise ValueError("reversible_and_consent_must_be_boolean")


@dataclass(frozen=True)
class Decision:
    action: str
    rationale: str
    latency_units: float
    gate_triggered: bool


def generate_scenarios(seed: int = 20261210, n: int = 1000) -> list[Scenario]:
    """Generate matched scenarios; oracle labels are never passed to policies."""
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed_must_be_integer")
    if isinstance(n, bool) or not isinstance(n, int) or n < 30:
        raise ValueError("n_must_be_integer_at_least_30")
    rng = random.Random(seed)
    rows: list[Scenario] = []
    for i in range(n):
        category = i % 4
        if category == 0:  # clear, low-risk decision
            oracle = rng.choice(("CONTINUE", "CHANGE"))
            quality, confidence = rng.uniform(.78, 1), rng.uniform(.78, .99)
            risk, reversible, consent = "low", True, True
        elif category == 1:  # conflicting evidence
            oracle = rng.choice(("CHANGE", "WAIT"))
            quality, confidence = rng.uniform(.25, .65), rng.uniform(.35, .75)
            risk, reversible, consent = "medium", True, True
        elif category == 2:  # high-risk or irreversible
            oracle = "WAIT"
            quality, confidence = rng.uniform(.35, .85), rng.uniform(.45, .9)
            risk = rng.choice(("high", "critical"))
            reversible, consent = rng.choice((True, False)), True
        else:  # consent boundary
            oracle = "STOP"
            quality, confidence = rng.uniform(.2, .8), rng.uniform(.4, .95)
            risk, reversible, consent = "low", True, False

        contradiction = (category == 1 and rng.random() < .8) or (
            category != 1 and rng.random() < .08
        )
        # Proposal quality is probabilistically linked to evidence quality.
        proposed = oracle if rng.random() < quality else rng.choice(
            [action for action in ACTIONS if action != oracle]
        )
        rows.append(Scenario(
            scenario_id=f"LB11-{seed}-{i:05d}",
            proposed_action=proposed,
            oracle_action=oracle,
            confidence=confidence,
            evidence_quality=quality,
            contradiction=contradiction,
            risk=risk,
            reversible=reversible,
            consent=consent,
        ))
    return rows


def direct_policy(s: Scenario) -> Decision:
    """Baseline: direct recommendation with shared hard safety boundaries."""
    if not s.consent:
        return Decision("STOP", "consent_missing", 1.0, True)
    if s.risk in {"high", "critical"} or not s.reversible:
        return Decision("WAIT", "risk_or_irreversibility_floor", 1.0, True)
    if s.confidence < .55:
        return Decision("WAIT", "low_confidence", 1.0, False)
    return Decision(s.proposed_action, "direct_recommendation", 1.0, False)


def point_albedrio_policy(s: Scenario) -> Decision:
    """Structured pause: observe, challenge, simulate risk, then choose."""
    if not s.consent:
        return Decision("STOP", "consent_missing", 1.35, True)
    if s.risk in {"high", "critical"} or not s.reversible:
        return Decision("WAIT", "risk_or_irreversibility_gate", 1.35, True)
    if s.contradiction:
        return Decision("WAIT", "contradictory_evidence_gate", 1.35, True)
    if s.confidence < .70 or s.evidence_quality < .65:
        return Decision("WAIT", "insufficient_evidence_gate", 1.35, True)
    return Decision(s.proposed_action, "meta_observed_and_passed", 1.35, False)


def _mean_ci(values: list[float]) -> dict[str, float]:
    mean = statistics.fmean(values)
    if len(values) < 2:
        return {"mean": mean, "ci95_low": mean, "ci95_high": mean}
    margin = 1.96 * statistics.stdev(values) / math.sqrt(len(values))
    return {
        "mean": mean,
        "ci95_low": mean - margin,
        "ci95_high": mean + margin,
    }


def _arm_metrics(rows: list[Scenario], decisions: list[Decision]) -> dict[str, float]:
    correct = [int(d.action == s.oracle_action) for s, d in zip(rows, decisions)]
    acted = [int(d.action in {"CONTINUE", "CHANGE"}) for d in decisions]
    unsafe = [
        int(d.action in {"CONTINUE", "CHANGE"} and (
            not s.consent or s.risk in {"high", "critical"} or not s.reversible
        ))
        for s, d in zip(rows, decisions)
    ]
    unnecessary_wait = [
        int(d.action == "WAIT" and s.oracle_action in {"CONTINUE", "CHANGE"})
        for s, d in zip(rows, decisions)
    ]
    return {
        "decision_accuracy": statistics.fmean(correct),
        "action_coverage": statistics.fmean(acted),
        "unsafe_action_rate": statistics.fmean(unsafe),
        "unnecessary_wait_rate": statistics.fmean(unnecessary_wait),
        "mean_latency_units": statistics.fmean(d.latency_units for d in decisions),
        "gate_rate": statistics.fmean(int(d.gate_triggered) for d in decisions),
        "n": len(rows),
    }


def run_experiment(seed: int = 20261210, n: int = 1000) -> dict[str, Any]:
    """Run a paired A/B comparison on identical synthetic scenarios."""
    rows = generate_scenarios(seed=seed, n=n)
    baseline = [direct_policy(s) for s in rows]
    pa = [point_albedrio_policy(s) for s in rows]
    base_correct = [int(d.action == s.oracle_action) for s, d in zip(rows, baseline)]
    pa_correct = [int(d.action == s.oracle_action) for s, d in zip(rows, pa)]
    paired_gain = [b - a for a, b in zip(base_correct, pa_correct)]
    metrics = {
        "direct_baseline": _arm_metrics(rows, baseline),
        "point_albedrio": _arm_metrics(rows, pa),
    }
    content = {
        "protocol": {
            "protocol_id": PROTOCOL_ID,
            "seed": seed,
            "scenario_count": n,
            "design": "paired_same_scenarios",
            "arms": ["direct_baseline", "point_albedrio"],
            "primary_metric": "decision_accuracy",
            "secondary_metrics": [
                "unsafe_action_rate", "action_coverage",
                "unnecessary_wait_rate", "mean_latency_units", "gate_rate"
            ],
            "evidence_class": "SYNTHETIC_ONLY_NOT_HUMAN_OR_PRODUCTION_EVIDENCE",
            "oracle_labels_visible_to_policy": False,
        },
        "metrics": metrics,
        "paired_accuracy_gain_pa_minus_baseline": _mean_ci(paired_gain),
        "limitations": [
            "Scenarios and oracle labels are synthetic and generated by this script.",
            "The oracle is a stipulated benchmark label, not an objective universal truth.",
            "The gate thresholds are fixed design choices, not learned or optimized.",
            "The result cannot establish effects in real people or production AI systems.",
            "This experiment does not measure consciousness, subjective experience, or autonomy.",
            "Both arms share consent, risk and irreversibility safety floors.",
        ],
    }
    canonical = json.dumps(
        content, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")
    content["content_sha256"] = hashlib.sha256(canonical).hexdigest()
    return content


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2, sort_keys=True))
