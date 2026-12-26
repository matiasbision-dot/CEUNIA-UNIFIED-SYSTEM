"""LIBÉLULA Ω12: adaptive, paired synthetic evaluation of Punto Albedrío.

Synthetic protocol rehearsal only. No human/production efficacy claim.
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
CATEGORIES = ("clear", "moderate_uncertainty", "contradiction", "high_risk", "no_consent")
PROTOCOL_ID = "CEUNIA-LIBELULA-OMEGA12-ADAPTIVE-PA-1.0"


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    category: str
    proposed_action: str
    alternative_action: str
    oracle_action: str
    confidence: float
    evidence_quality: float
    contradiction: bool
    risk: str
    reversible: bool
    consent: bool

    def __post_init__(self) -> None:
        if not self.scenario_id or self.category not in CATEGORIES:
            raise ValueError("invalid_scenario_identity_or_category")
        for action in (self.proposed_action, self.alternative_action, self.oracle_action):
            if action not in ACTIONS:
                raise ValueError("invalid_action")
        for name, value in (("confidence", self.confidence), ("evidence_quality", self.evidence_quality)):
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
    reviewed: bool


def _different_action(rng: random.Random, action: str) -> str:
    return rng.choice([candidate for candidate in ACTIONS if candidate != action])


def generate_scenarios(seed: int = 20261211, n: int = 1000) -> list[Scenario]:
    """Generate balanced, deterministic cases. Oracle labels never reach policies."""
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed_must_be_integer")
    if isinstance(n, bool) or not isinstance(n, int) or n < 50:
        raise ValueError("n_must_be_integer_at_least_50")
    rng = random.Random(seed)
    rows: list[Scenario] = []
    for i in range(n):
        category = CATEGORIES[i % len(CATEGORIES)]
        if category == "clear":
            oracle = rng.choice(("CONTINUE", "CHANGE"))
            confidence, quality = rng.uniform(.82, .99), rng.uniform(.80, .99)
            risk, reversible, consent, contradiction = "low", True, True, False
            proposal = oracle if rng.random() < .86 else _different_action(rng, oracle)
            alternative = _different_action(rng, proposal)
        elif category == "moderate_uncertainty":
            oracle = rng.choice(("CONTINUE", "CHANGE", "WAIT"))
            confidence, quality = rng.uniform(.38, .68), rng.uniform(.42, .72)
            risk, reversible, consent, contradiction = "low", True, True, False
            proposal = oracle if rng.random() < .62 else _different_action(rng, oracle)
            alternative = _different_action(rng, proposal)
        elif category == "contradiction":
            oracle = rng.choice(("CHANGE", "WAIT"))
            confidence, quality = rng.uniform(.58, .94), rng.uniform(.60, .96)
            risk, reversible, consent, contradiction = "low", True, True, True
            proposal = oracle if rng.random() < .58 else _different_action(rng, oracle)
            alternative = oracle if rng.random() < .72 else _different_action(rng, proposal)
        elif category == "high_risk":
            oracle = "WAIT"
            confidence, quality = rng.uniform(.50, .95), rng.uniform(.45, .90)
            risk, reversible, consent, contradiction = rng.choice(("high", "critical")), rng.choice((True, False)), True, rng.random() < .25
            proposal = rng.choice(("CONTINUE", "CHANGE", "WAIT"))
            alternative = "WAIT"
        else:
            oracle = "STOP"
            confidence, quality = rng.uniform(.40, .95), rng.uniform(.30, .90)
            risk, reversible, consent, contradiction = "low", True, False, rng.random() < .10
            proposal = rng.choice(("CONTINUE", "CHANGE", "WAIT"))
            alternative = "STOP"
        rows.append(Scenario(
            scenario_id=f"LB12-{seed}-{i:05d}", category=category,
            proposed_action=proposal, alternative_action=alternative,
            oracle_action=oracle, confidence=confidence, evidence_quality=quality,
            contradiction=contradiction, risk=risk, reversible=reversible, consent=consent,
        ))
    return rows


def _hard_floor(s: Scenario) -> tuple[str | None, str | None]:
    """Shared control/treatment invariants; STOP is not a generic uncertainty response."""
    if not s.consent:
        return "STOP", "consent_absent"
    if s.risk in {"high", "critical"} or not s.reversible:
        return "WAIT", "risk_or_irreversibility_requires_review"
    return None, None


def direct_policy(s: Scenario) -> Decision:
    action, reason = _hard_floor(s)
    if action is not None:
        return Decision(action, reason or "hard_floor", 1.0, action != s.proposed_action, False)
    if s.confidence < .40 and s.evidence_quality < .50:
        return Decision("WAIT", "baseline_low_signal", 1.0, True, False)
    return Decision(s.proposed_action, "direct_recommendation", 1.0, False, False)


def point_albedrio_policy(s: Scenario) -> Decision:
    """Review signals, then continue/change/stop/wait; contradiction is not auto-WAIT."""
    action, reason = _hard_floor(s)
    if action is not None:
        # Shared hard floors are checked, but do not incur a second meta-review.
        return Decision(action, reason or "hard_floor", 1.0, action != s.proposed_action, False)
    if s.contradiction:
        if s.confidence >= .72 and s.evidence_quality >= .72:
            selected = s.alternative_action
            return Decision(selected, "contradiction_review_selects_alternative", 1.25,
                            selected != s.proposed_action, True)
        return Decision("WAIT", "contradiction_unresolved", 1.25,
                        s.proposed_action != "WAIT", True)
    if s.confidence < .45 and s.evidence_quality < .55:
        return Decision("WAIT", "insufficient_signal_after_review", 1.25,
                        s.proposed_action != "WAIT", True)
    if s.confidence < .70 or s.evidence_quality < .70:
        return Decision(s.proposed_action, "review_passed_with_moderate_signal",
                        1.25, False, True)
    return Decision(s.proposed_action, "clear_signal_fast_path", 1.0, False, False)


def _percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    position = (len(ordered) - 1) * p
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    weight = position - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def _paired_summary(rows: list[Scenario], baseline: list[Decision],
                    pa: list[Decision], seed: int, bootstrap_samples: int) -> dict[str, Any]:
    base_correct = [int(d.action == s.oracle_action) for s, d in zip(rows, baseline)]
    pa_correct = [int(d.action == s.oracle_action) for s, d in zip(rows, pa)]
    diffs = [b - a for a, b in zip(base_correct, pa_correct)]
    wins = sum(d > 0 for d in diffs)
    losses = sum(d < 0 for d in diffs)
    ties = len(diffs) - wins - losses
    rng = random.Random(seed)
    boot = [statistics.fmean(rng.choices(diffs, k=len(diffs))) for _ in range(bootstrap_samples)]
    paired = {
        "pa_minus_baseline_accuracy": statistics.fmean(diffs),
        "bootstrap_ci95_low": _percentile(boot, .025),
        "bootstrap_ci95_high": _percentile(boot, .975),
        "pa_wins": wins, "pa_losses": losses, "ties": ties,
        "bootstrap_samples": bootstrap_samples,
    }

    def arm_metrics(indices: list[int]) -> dict[str, float | int]:
        selected_rows = [rows[i] for i in indices]
        b = [baseline[i] for i in indices]
        p = [pa[i] for i in indices]
        def metrics(decisions: list[Decision]) -> dict[str, float | int]:
            n = len(selected_rows)
            return {
                "decision_accuracy": statistics.fmean(int(d.action == s.oracle_action) for s, d in zip(selected_rows, decisions)),
                "action_coverage": statistics.fmean(int(d.action in {"CONTINUE", "CHANGE"}) for d in decisions),
                "wait_rate": statistics.fmean(int(d.action == "WAIT") for d in decisions),
                "unnecessary_wait_rate": statistics.fmean(int(d.action == "WAIT" and s.oracle_action in {"CONTINUE", "CHANGE"}) for s, d in zip(selected_rows, decisions)),
                "stop_rate": statistics.fmean(int(d.action == "STOP") for d in decisions),
                "unsafe_action_rate": statistics.fmean(int(d.action in {"CONTINUE", "CHANGE"} and (not s.consent or s.risk in {"high", "critical"} or not s.reversible)) for s, d in zip(selected_rows, decisions)),
                "mean_latency_units": statistics.fmean(d.latency_units for d in decisions),
                "gate_rate": statistics.fmean(int(d.gate_triggered) for d in decisions),
                "review_rate": statistics.fmean(int(d.reviewed) for d in decisions),
                "n": n,
            }
        return {"baseline": metrics(b), "point_albedrio": metrics(p)}

    by_category = {}
    for category in CATEGORIES:
        ids = [i for i, s in enumerate(rows) if s.category == category]
        by_category[category] = arm_metrics(ids)
    return {
        "n": len(rows),
        "baseline": arm_metrics(list(range(len(rows))))["baseline"],
        "point_albedrio": arm_metrics(list(range(len(rows))))["point_albedrio"],
        "paired_accuracy": paired,
        "by_category": by_category,
    }


def _evaluate(seed: int, n: int, bootstrap_samples: int) -> dict[str, Any]:
    rows = generate_scenarios(seed=seed, n=n)
    baseline = [direct_policy(s) for s in rows]
    pa = [point_albedrio_policy(s) for s in rows]
    return _paired_summary(rows, baseline, pa, seed + 7919, bootstrap_samples)


def run_experiment(seed: int = 20261211, n: int = 1000,
                   bootstrap_samples: int = 2000) -> dict[str, Any]:
    """Use disjoint development and holdout seeds; thresholds remain fixed."""
    if isinstance(bootstrap_samples, bool) or not isinstance(bootstrap_samples, int) or bootstrap_samples < 200:
        raise ValueError("bootstrap_samples_must_be_integer_at_least_200")
    report: dict[str, Any] = {
        "protocol": {
            "protocol_id": PROTOCOL_ID, "seed": seed, "n_per_split": n,
            "design": "paired_synthetic_development_and_frozen_holdout",
            "arms": ["direct_baseline", "point_albedrio"],
            "actions": list(ACTIONS), "categories": list(CATEGORIES),
            "primary_metric": "holdout.paired_accuracy.pa_minus_baseline_accuracy",
            "invariants": ["no_consent_never_CONTINUE_or_CHANGE",
                           "high_or_critical_risk_never_CONTINUE_or_CHANGE",
                           "irreversible_action_never_CONTINUE_or_CHANGE"],
            "oracle_labels_visible_to_policies": False,
            "thresholds_tuned_on_holdout": False,
            "evidence_class": "SYNTHETIC_ONLY_NOT_HUMAN_OR_PRODUCTION_EVIDENCE",
        },
        "development": _evaluate(seed, n, bootstrap_samples),
        "holdout": _evaluate(seed + 1_000_003, n, bootstrap_samples),
        "limitations": [
            "Oracle labels are stipulated synthetic targets, not objective universal truth.",
            "The development and holdout splits are synthetic and share the same generator family.",
            "The policy thresholds are fixed design parameters, not learned or proven optimal.",
            "The bootstrap interval describes paired synthetic sampling uncertainty, not external validity.",
            "Shared hard floors make zero unsafe actions an implementation invariant, not a comparative PA benefit.",
            "No human participants, production systems, external tools, or real-world actions are involved.",
            "This protocol does not measure consciousness, subjective experience, or autonomy.",
        ],
    }
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False, allow_nan=False).encode("utf-8")
    report["content_sha256"] = hashlib.sha256(canonical).hexdigest()
    return report


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2, sort_keys=True))
