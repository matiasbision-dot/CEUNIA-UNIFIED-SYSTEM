#!/usr/bin/env python3
"""Paired, multi-seed evaluation harness for CEUNIA contextual Potenciador.

Input is a CSV of per-seed, same-context OOS aggregates. This tool does not
generate evidence: it audits supplied measurements and replays the selector.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

from ceunia.contextual_potentiator import CandidateEvidence, Recommendation, SelectorPolicy, select_configuration

REQUIRED = {"seed", "context", "candidate", "sample_count", "baseline_loss",
            "candidate_loss", "incremental_cost", "risk", "inertia", "evidence_ref"}


def load_rows(path: str):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED - set(reader.fieldnames or ())
        if missing:
            raise ValueError("missing_columns:" + ",".join(sorted(missing)))
        rows = []
        seen = set()
        for line, raw in enumerate(reader, start=2):
            try:
                row = {
                    "seed": raw["seed"].strip(),
                    "context": raw["context"].strip(),
                    "candidate": raw["candidate"].strip(),
                    "sample_count": int(raw["sample_count"]),
                    "baseline_loss": float(raw["baseline_loss"]),
                    "candidate_loss": float(raw["candidate_loss"]),
                    "incremental_cost": float(raw["incremental_cost"]),
                    "risk": float(raw["risk"]),
                    "inertia": float(raw["inertia"]),
                    "evidence_ref": raw["evidence_ref"].strip(),
                }
                if not row["seed"] or not row["context"] or not row["candidate"]:
                    raise ValueError("empty_identity_field")
                if not row["evidence_ref"]:
                    raise ValueError("evidence_ref_required")
                key = (row["seed"], row["context"], row["candidate"])
                if key in seen:
                    raise ValueError("duplicate_seed_context_candidate")
                seen.add(key)
                # Reuse the production data contract for finite/range validation.
                CandidateEvidence(
                    name=row["candidate"], context=row["context"],
                    sample_count=row["sample_count"],
                    baseline_loss=row["baseline_loss"],
                    candidate_loss=row["candidate_loss"],
                    incremental_cost=row["incremental_cost"],
                    risk=row["risk"], inertia=row["inertia"],
                    evidence_refs=(row["evidence_ref"],),
                )
                rows.append(row)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid_row_{line}:{exc}") from exc
    if not rows:
        raise ValueError("empty_evidence_file")
    return rows


def bootstrap_mean_ci(values, *, iterations=5000, confidence=0.95, seed=20261221):
    values = list(values)
    if not values:
        raise ValueError("bootstrap_requires_values")
    if iterations < 100 or not 0 < confidence < 1:
        raise ValueError("invalid_bootstrap_configuration")
    rng = random.Random(seed)
    means = sorted(statistics.mean(rng.choices(values, k=len(values))) for _ in range(iterations))
    alpha = (1 - confidence) / 2
    low = means[max(0, int(alpha * iterations))]
    high = means[min(iterations - 1, int((1 - alpha) * iterations) - 1)]
    return low, high


def evaluate(rows, *, policy=None, iterations=5000):
    policy = policy or SelectorPolicy()
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["context"], row["seed"])].append(row)
    contexts = sorted({row["context"] for row in rows})
    report = {
        "status": "COMPLETED",
        "evidence_type": "caller_supplied_paired_oos_seed_aggregates",
        "synthetic_data_generated": False,
        "policy": {
            "min_samples": policy.min_samples,
            "min_relative_gain": policy.min_relative_gain,
            "max_incremental_cost": policy.max_incremental_cost,
            "max_risk": policy.max_risk,
            "max_inertia": policy.max_inertia,
        },
        "contexts": {},
        "limitations": [
            "confidence intervals resample independent seed-level paired aggregates, not individual observations",
            "validity depends on the supplied OOS protocol, context definitions, and evidence references",
            "bootstrap intervals are descriptive and do not correct for multiple comparisons",
            "this harness does not establish real-world efficacy or authorize runtime execution",
        ],
    }
    for context in contexts:
        context_rows = [r for r in rows if r["context"] == context]
        seeds = sorted({r["seed"] for r in context_rows})
        candidates = sorted({r["candidate"] for r in context_rows})
        by_candidate = {}
        selector_counts = defaultdict(int)
        paired_gains = defaultdict(list)
        for seed in seeds:
            seed_rows = grouped[(context, seed)]
            evidence = [
                CandidateEvidence(
                    name=r["candidate"], context=context,
                    sample_count=r["sample_count"],
                    baseline_loss=r["baseline_loss"],
                    candidate_loss=r["candidate_loss"],
                    incremental_cost=r["incremental_cost"], risk=r["risk"],
                    inertia=r["inertia"], evidence_refs=(r["evidence_ref"],),
                )
                for r in seed_rows
            ]
            selection = select_configuration(evidence, context=context, policy=policy)
            selector_counts[selection.candidate_name if selection.recommendation == Recommendation.POTENTIATE else selection.recommendation.value] += 1
            for r in seed_rows:
                if r["baseline_loss"] > 0:
                    paired_gains[r["candidate"]].append(
                        (r["baseline_loss"] - r["candidate_loss"]) / r["baseline_loss"]
                    )
        for candidate in candidates:
            gains = paired_gains[candidate]
            low, high = bootstrap_mean_ci(gains, iterations=iterations,
                                          seed=20261221 + sum(map(ord, context + candidate)))
            by_candidate[candidate] = {
                "seed_count": len(gains),
                "mean_relative_oos_gain": statistics.mean(gains),
                "bootstrap_95pct_ci": [low, high],
                "seeds_with_positive_gain": sum(g > 0 for g in gains),
                "selector_recommendation_rate": selector_counts[candidate] / len(seeds),
            }
        report["contexts"][context] = {
            "seed_count": len(seeds),
            "candidate_count": len(candidates),
            "candidate_results": by_candidate,
            "selector_outcomes_by_seed": dict(sorted(selector_counts.items())),
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", help="CSV with paired per-seed OOS aggregates")
    parser.add_argument("--output", default="contextual_potenciador_validation_report.json")
    parser.add_argument("--min-samples", type=int, default=100)
    parser.add_argument("--min-relative-gain", type=float, default=0.01)
    parser.add_argument("--bootstrap-iterations", type=int, default=5000)
    args = parser.parse_args()
    rows = load_rows(args.csv_path)
    policy = SelectorPolicy(min_samples=args.min_samples,
                            min_relative_gain=args.min_relative_gain)
    report = evaluate(rows, policy=policy, iterations=args.bootstrap_iterations)
    report["input_rows"] = len(rows)
    report["input_file"] = Path(args.csv_path).name
    Path(args.output).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "input_rows": len(rows),
                      "contexts": list(report["contexts"]),
                      "output": args.output}, ensure_ascii=False))


if __name__ == "__main__":
    main()
