"""Descriptive bootstrap screen for A/B task-form equivalence.

Input is a CSV of independent pilot reviewers, one row per reviewer/variant/pair.
This tool does not recruit participants, generate observations, or establish
scientific equivalence from inadequate samples. It reports a conservative
screen against predeclared engineering margins.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
from pathlib import Path
from typing import Iterable


REQUIRED = {
    "pair_id", "variant", "completion_minutes", "acceptance_pass",
    "perceived_difficulty", "ambiguity",
}


def _percentile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot calculate percentile from empty sample")
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def _median(values: list[float]) -> float:
    if not values:
        raise ValueError("empty measurement group")
    return float(statistics.median(values))


def _bootstrap_ci(
    a: list[float],
    b: list[float],
    statistic,
    *,
    iterations: int,
    seed: int,
) -> tuple[float, float]:
    rng = random.Random(seed)
    samples: list[float] = []
    for _ in range(iterations):
        draw_a = [a[rng.randrange(len(a))] for _ in a]
        draw_b = [b[rng.randrange(len(b))] for _ in b]
        samples.append(float(statistic(draw_a, draw_b)))
    return _percentile(samples, 0.025), _percentile(samples, 0.975)


def _parse_rows(rows: Iterable[dict[str, str]]) -> dict[str, dict[str, list[dict]]]:
    grouped: dict[str, dict[str, list[dict]]] = {}
    for line_number, row in enumerate(rows, start=2):
        missing = REQUIRED - set(row)
        if missing:
            raise ValueError(f"missing CSV columns: {sorted(missing)}")
        pair = row["pair_id"].strip()
        variant = row["variant"].strip().upper()
        if not pair or variant not in {"A", "B"}:
            raise ValueError(f"invalid pair_id or variant at CSV row {line_number}")
        try:
            minutes = float(row["completion_minutes"])
            passed = int(row["acceptance_pass"])
            difficulty = float(row["perceived_difficulty"])
            ambiguity = int(row["ambiguity"])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"invalid numeric value at CSV row {line_number}") from exc
        if not math.isfinite(minutes) or minutes <= 0:
            raise ValueError(f"completion_minutes must be finite and positive at row {line_number}")
        if passed not in {0, 1} or ambiguity not in {0, 1}:
            raise ValueError(f"acceptance_pass and ambiguity must be 0 or 1 at row {line_number}")
        if not math.isfinite(difficulty) or not 1 <= difficulty <= 7:
            raise ValueError(f"perceived_difficulty must be between 1 and 7 at row {line_number}")
        grouped.setdefault(pair, {"A": [], "B": []})[variant].append({
            "minutes": minutes,
            "passed": passed,
            "difficulty": difficulty,
            "ambiguity": ambiguity,
        })
    return grouped


def analyze_rows(
    rows: Iterable[dict[str, str]],
    *,
    iterations: int = 10000,
    seed: int = 20261210,
    min_per_arm: int = 20,
) -> dict:
    if iterations < 1000:
        raise ValueError("use at least 1000 bootstrap iterations")
    if min_per_arm < 2:
        raise ValueError("min_per_arm must be at least 2")
    grouped = _parse_rows(rows)
    if not grouped:
        raise ValueError("no pilot observations supplied")

    results = {}
    for pair_index, pair_id in enumerate(sorted(grouped)):
        arm_a, arm_b = grouped[pair_id]["A"], grouped[pair_id]["B"]
        if not arm_a or not arm_b:
            results[pair_id] = {
                "status": "INCOMPLETE",
                "n_a": len(arm_a),
                "n_b": len(arm_b),
                "equivalence_cleared": False,
                "reason": "both independent variants need observations",
            }
            continue

        a_time = [r["minutes"] for r in arm_a]
        b_time = [r["minutes"] for r in arm_b]
        a_diff = [r["difficulty"] for r in arm_a]
        b_diff = [r["difficulty"] for r in arm_b]
        a_pass = [float(r["passed"]) for r in arm_a]
        b_pass = [float(r["passed"]) for r in arm_b]
        a_amb = [float(r["ambiguity"]) for r in arm_a]
        b_amb = [float(r["ambiguity"]) for r in arm_b]

        time_point = _median(b_time) / _median(a_time)
        difficulty_point = _median(b_diff) - _median(a_diff)
        pass_point = statistics.mean(b_pass) - statistics.mean(a_pass)
        ambiguity_point = statistics.mean(b_amb) - statistics.mean(a_amb)

        time_ci = _bootstrap_ci(
            a_time, b_time, lambda x, y: _median(y) / _median(x),
            iterations=iterations, seed=seed + pair_index * 11 + 1,
        )
        difficulty_ci = _bootstrap_ci(
            a_diff, b_diff, lambda x, y: _median(y) - _median(x),
            iterations=iterations, seed=seed + pair_index * 11 + 2,
        )
        pass_ci = _bootstrap_ci(
            a_pass, b_pass, lambda x, y: statistics.mean(y) - statistics.mean(x),
            iterations=iterations, seed=seed + pair_index * 11 + 3,
        )
        ambiguity_ci = _bootstrap_ci(
            a_amb, b_amb, lambda x, y: statistics.mean(y) - statistics.mean(x),
            iterations=iterations, seed=seed + pair_index * 11 + 4,
        )

        enough = min(len(arm_a), len(arm_b)) >= min_per_arm
        time_ok = time_ci[0] >= 0.80 and time_ci[1] <= 1.25
        difficulty_ok = difficulty_ci[0] >= -1.0 and difficulty_ci[1] <= 1.0
        pass_ok = pass_ci[0] >= -0.10 and pass_ci[1] <= 0.10
        cleared = enough and time_ok and difficulty_ok and pass_ok

        results[pair_id] = {
            "status": "SCREEN_PASS" if cleared else "NOT_CLEARED",
            "n_a": len(arm_a),
            "n_b": len(arm_b),
            "minimum_per_arm_met": enough,
            "completion_time_median_ratio_b_over_a": time_point,
            "completion_time_ratio_95pct_bootstrap_ci": list(time_ci),
            "perceived_difficulty_median_difference_b_minus_a": difficulty_point,
            "perceived_difficulty_95pct_bootstrap_ci": list(difficulty_ci),
            "acceptance_pass_rate_difference_b_minus_a": pass_point,
            "acceptance_pass_rate_difference_95pct_bootstrap_ci": list(pass_ci),
            "ambiguity_rate_difference_b_minus_a": ambiguity_point,
            "ambiguity_rate_difference_95pct_bootstrap_ci": list(ambiguity_ci),
            "margins": {
                "time_ratio": [0.80, 1.25],
                "difficulty_difference": [-1.0, 1.0],
                "acceptance_pass_rate_difference": [-0.10, 0.10],
            },
            "checks": {
                "time": time_ok,
                "difficulty": difficulty_ok,
                "acceptance_pass_rate": pass_ok,
            },
            "equivalence_cleared": cleared,
            "reason": None if cleared else "one or more confidence intervals or sample-size checks did not meet the predeclared screen",
        }

    return {
        "schema_version": "1.0",
        "method": "independent-arm percentile bootstrap, 95% intervals",
        "iterations": iterations,
        "seed": seed,
        "minimum_per_arm": min_per_arm,
        "pairs": results,
        "interpretation": (
            "SCREEN_PASS means only that this dataset passed the stated engineering screen. "
            "It is not proof of universal or confirmatory equivalence. NOT_CLEARED includes "
            "both evidence of mismatch and insufficient precision; inspect intervals and sample size."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--output", type=Path, default=Path("task_equivalence_report.json"))
    parser.add_argument("--iterations", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=20261210)
    parser.add_argument("--min-per-arm", type=int, default=20)
    args = parser.parse_args()

    with args.csv_path.open(newline="", encoding="utf-8") as handle:
        report = analyze_rows(
            csv.DictReader(handle),
            iterations=args.iterations,
            seed=args.seed,
            min_per_arm=args.min_per_arm,
        )
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "pairs": report["pairs"]}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
