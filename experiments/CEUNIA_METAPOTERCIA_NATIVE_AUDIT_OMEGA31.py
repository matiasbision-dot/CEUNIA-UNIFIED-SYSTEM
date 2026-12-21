#!/usr/bin/env python3
"""Audit native CEUNIA MetaPotercia episode_results.csv without inventing fields.

Compares each arm with Core using paired (family, seed) MAE values.
This is a benchmark audit, not a replay of the contextual selector.
"""
import argparse
import csv
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

REQUIRED = {"family", "seed", "arm", "MAE"}


def read_native_csv(path):
    rows = []
    seen = set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED - set(reader.fieldnames or ())
        if missing:
            raise ValueError("missing_columns:" + ",".join(sorted(missing)))
        for line, raw in enumerate(reader, 2):
            try:
                row = {
                    "family": raw["family"].strip(),
                    "seed": str(raw["seed"]).strip(),
                    "arm": raw["arm"].strip(),
                    "MAE": float(raw["MAE"]),
                }
                if not all((row["family"], row["seed"], row["arm"])):
                    raise ValueError("empty_identity")
                if row["MAE"] < 0 or not __import__("math").isfinite(row["MAE"]):
                    raise ValueError("MAE_must_be_finite_nonnegative")
                key = (row["family"], row["seed"], row["arm"])
                if key in seen:
                    raise ValueError("duplicate_family_seed_arm")
                seen.add(key)
                rows.append(row)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid_row_{line}:{exc}") from exc
    if not rows:
        raise ValueError("empty_csv")
    return rows


def bootstrap_ci(values, iterations=10000, seed=20261221):
    values = list(values)
    if len(values) < 2:
        raise ValueError("at_least_two_paired_seeds_required")
    rng = random.Random(seed)
    means = sorted(statistics.mean(rng.choices(values, k=len(values)))
                   for _ in range(iterations))
    return [means[int(0.025 * iterations)],
            means[min(iterations - 1, int(0.975 * iterations) - 1)]]


def audit(rows, iterations=10000):
    grouped = defaultdict(dict)
    for row in rows:
        grouped[(row["family"], row["seed"])][row["arm"]] = row["MAE"]
    families = sorted({r["family"] for r in rows})
    results = {}
    for family in families:
        pairs = [(seed, arms) for (fam, seed), arms in grouped.items()
                 if fam == family and "Core" in arms]
        arms = sorted({arm for _, values in pairs for arm in values if arm != "Core"})
        family_result = {}
        for arm in arms:
            paired = [(seed, values[arm] - values["Core"])
                      for seed, values in pairs if arm in values]
            diffs = [d for _, d in paired]
            if len(diffs) < 2:
                family_result[arm] = {"paired_seeds": len(diffs),
                                      "status": "insufficient_pairs"}
                continue
            lo, hi = bootstrap_ci(diffs, iterations,
                                  seed=20261221 + sum(map(ord, family + arm)))
            family_result[arm] = {
                "paired_seeds": len(diffs),
                "mean_MAE_difference_vs_Core": statistics.mean(diffs),
                "bootstrap_95pct_CI": [lo, hi],
                "seeds_improved": sum(d < 0 for d in diffs),
                "seeds_deteriorated": sum(d > 0 for d in diffs),
                "descriptive_interpretation": (
                    "improvement" if hi < 0 else
                    "deterioration" if lo > 0 else "inconclusive"
                ),
            }
        results[family] = family_result
    return {
        "status": "completed",
        "source_schema": "native_metapotercia_episode_results",
        "metric": "MAE; lower_is_better",
        "pairing": "same_family_and_seed_against_Core",
        "families": results,
        "limitations": [
            "This is a synthetic benchmark audit, not real-world validation.",
            "Bootstrap intervals resample independent seed-level paired differences.",
            "Intervals are descriptive and do not adjust for multiple comparisons.",
            "Missing arms are not imputed; only complete pairs are compared.",
            "No cost, risk, inertia, or selector recommendation is inferred from this CSV.",
            "This audit does not replay or validate the contextual Potenciador policy."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    parser.add_argument("--output", default="metapotercia_native_audit_omega31.json")
    parser.add_argument("--bootstrap-iterations", type=int, default=10000)
    args = parser.parse_args()
    report = audit(read_native_csv(args.csv_path), args.bootstrap_iterations)
    report["input_file"] = Path(args.csv_path).name
    Path(args.output).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\\n",
                                 encoding="utf-8")
    print(json.dumps({"status": report["status"], "families": list(report["families"]),
                      "output": args.output}, ensure_ascii=False))


if __name__ == "__main__":
    main()
