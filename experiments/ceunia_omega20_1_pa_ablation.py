"""Ω20.1 ablation: isolate aggregation and PA selection rules."""
from __future__ import annotations
from dataclasses import asdict, dataclass
import hashlib
import json
from statistics import mean
try:
    from experiments.ceunia_omega20_singular01 import _task_bank, _prob, _clip
except ModuleNotFoundError:  # direct script execution from the experiments directory
    from ceunia_omega20_singular01 import _task_bank, _prob, _clip

ARMS = ("A0_ensemble_mean", "A1_majority_vote",
        "A2_disagreement_gated_mean", "A3_history_gated_pa")


@dataclass(frozen=True)
class AblationTrial:
    seed: int
    episode: int
    family: int
    drifted: bool
    arm: str
    prediction: float
    target: int
    correct: int
    pa_intervention: int


def _run(seed: int, bank, arm: str):
    lead_errors = {f: [] for f in range(4)}
    team_errors = {f: [] for f in range(4)}
    rows = []
    for episode, family, drifted, target, signals in bank:
        raw = [_prob(x) for x in signals]
        votes = [int(p >= 0.5) for p in raw]
        disagreement = int(len(set(votes)) > 1)
        team = mean(raw)
        if arm == "A0_ensemble_mean":
            prediction, intervention = team, 0
        elif arm == "A1_majority_vote":
            prediction, intervention = sum(votes) / len(votes), 0
        elif arm == "A2_disagreement_gated_mean":
            prediction = team if disagreement else raw[0]
            intervention = disagreement
        elif arm == "A3_history_gated_pa":
            if disagreement:
                lead_loss = mean(lead_errors[family][-20:]) if lead_errors[family] else 0.25
                team_loss = mean(team_errors[family][-20:]) if team_errors[family] else 0.25
                prediction = team if team_loss <= lead_loss else raw[0]
            else:
                prediction = raw[0]
            intervention = disagreement
        else:
            raise ValueError(arm)
        prediction = _clip(prediction)
        rows.append(AblationTrial(seed, episode, family, drifted, arm,
                                  prediction, target,
                                  int((prediction >= .5) == bool(target)),
                                  intervention))
        lead_errors[family].append(abs(target - raw[0]))
        team_errors[family].append(abs(target - team))
    return rows


def run_ablation(seeds: int = 12, episodes: int = 120) -> dict:
    if (isinstance(seeds, bool) or not isinstance(seeds, int)
            or isinstance(episodes, bool) or not isinstance(episodes, int)
            or seeds < 2 or episodes < 20 or episodes % 4):
        raise ValueError("use >=2 seeds and >=20 episodes divisible by four")
    trials = []
    for seed in range(seeds):
        bank = _task_bank(seed, episodes)
        for arm in ARMS:
            trials.extend(_run(seed, bank, arm))
    metrics = {}
    for arm in ARMS:
        rows = [r for r in trials if r.arm == arm]
        post = [r for r in rows if r.drifted]
        metrics[arm] = {
            "n": len(rows),
            "accuracy": mean(r.correct for r in rows),
            "brier": mean((r.prediction-r.target)**2 for r in rows),
            "post_drift_accuracy": mean(r.correct for r in post),
            "pa_intervention_rate": mean(r.pa_intervention for r in rows),
        }
    paired = {}
    for arm in ARMS[1:]:
        deltas = []
        for seed in range(seeds):
            a = [r for r in trials if r.seed == seed and r.arm == ARMS[0]]
            b = [r for r in trials if r.seed == seed and r.arm == arm]
            deltas.append(mean(r.correct for r in b)-mean(r.correct for r in a))
        paired[arm] = {"mean_accuracy_delta_vs_A0": mean(deltas),
                       "seed_level_deltas": deltas, "n_paired_seeds": seeds}
    payload = {
        "protocol": "CEUNIA-OMEGA20.1-PA-ABLATION-v1",
        "evidence_class": "SYNTHETIC_ABLATION",
        "seeds": seeds, "episodes_per_seed": episodes,
        "arms": list(ARMS), "metrics": metrics,
        "paired_seed_comparisons_vs_A0": paired,
        "limitations": [
            "Synthetic task bank and synthetic policies only.",
            "A2 isolates disagreement-gated aggregation; A3 adds historical error-based selection.",
            "This ablation does not test a production Meta-Administrator.",
            "Seed-level deltas are descriptive, not population or causal claims.",
            "No metric measures subjective consciousness."
        ],
        "trials": [asdict(r) for r in trials],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    payload["sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    return payload


if __name__ == "__main__":
    report = run_ablation()
    with open("/tmp/ceunia_omega20_1_pa_ablation_report.json", "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, sort_keys=True, allow_nan=False)
    print(json.dumps({k:v for k,v in report.items() if k != "trials"},
                     indent=2, sort_keys=True))
