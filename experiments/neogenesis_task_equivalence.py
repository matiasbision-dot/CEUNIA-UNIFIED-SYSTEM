"""Conservative A/B task-form equivalence screen.

CSV contains one independent pilot reviewer per pair/variant observation.
Each reviewer may assess only one variant of a given pair. The screen combines
distribution-free median intervals and conservative Wilson score intervals.

This tool does not recruit participants, generate observations, or prove
scientific equivalence. It applies predeclared engineering margins to supplied
pilot data and returns NOT_CLEARED when precision is inadequate.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Iterable


REQUIRED = {
    "pair_id", "reviewer_code", "variant", "completion_minutes",
    "acceptance_pass", "perceived_difficulty", "ambiguity",
}
Z_975 = 1.959963984540054


def _binomial_cdf(k: int, n: int) -> float:
    if k < 0:
        return 0.0
    return sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)


def _median_ci(values: list[float], alpha: float = 0.05) -> tuple[float, float]:
    """Distribution-free order-statistic interval for a population median."""
    ordered = sorted(values)
    n = len(ordered)
    selected_k = None
    for k in range(1, (n // 2) + 1):
        if _binomial_cdf(k - 1, n) <= alpha / 2:
            selected_k = k
        else:
            break
    if selected_k is None:
        return float("-inf"), float("inf")
    return ordered[selected_k - 1], ordered[n - selected_k]


def _wilson_interval(successes: int, n: int, z: float = Z_975) -> tuple[float, float]:
    if n <= 0:
        raise ValueError("Wilson interval requires at least one observation")
    p = successes / n
    z2 = z * z
    denominator = 1 + z2 / n
    center = (p + z2 / (2 * n)) / denominator
    half = z * math.sqrt((p * (1 - p) / n) + z2 / (4 * n * n)) / denominator
    return max(0.0, center - half), min(1.0, center + half)


def _difference_interval(
    successes_a: int, n_a: int, successes_b: int, n_b: int,
) -> tuple[float, float]:
    """Conservative Wilson/Newcombe-style interval for p(B)-p(A)."""
    low_a, high_a = _wilson_interval(successes_a, n_a)
    low_b, high_b = _wilson_interval(successes_b, n_b)
    return low_b - high_a, high_b - low_a


def _parse_rows(rows: Iterable[dict[str, str]]) -> dict[str, dict[str, list[dict]]]:
    grouped: dict[str, dict[str, list[dict]]] = {}
    seen_reviewers: set[tuple[str, str]] = set()
    for line_number, row in enumerate(rows, start=2):
        missing = REQUIRED - set(row)
        if missing:
            raise ValueError(f"missing CSV columns: {sorted(missing)}")
        pair = row["pair_id"].strip()
        reviewer = row["reviewer_code"].strip()
        variant = row["variant"].strip().upper()
        if not pair or not reviewer or variant not in {"A", "B"}:
            raise ValueError(f"invalid pair_id, reviewer_code or variant at CSV row {line_number}")
        reviewer_key = (pair, reviewer)
        if reviewer_key in seen_reviewers:
            raise ValueError(
                f"reviewer {reviewer!r} appears more than once for pair {pair!r}; "
                "one reviewer may assess only one variant per pair"
            )
        seen_reviewers.add(reviewer_key)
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
            "reviewer_code": reviewer,
            "minutes": minutes,
            "passed": passed,
            "difficulty": difficulty,
            "ambiguity": ambiguity,
        })
    return grouped


def analyze_rows(
    rows: Iterable[dict[str, str]],
    *,
    min_per_arm: int = 20,
) -> dict:
    if min_per_arm < 2:
        raise ValueError("min_per_arm must be at least 2")
    grouped = _parse_rows(rows)
    if not grouped:
        raise ValueError("no pilot observations supplied")

    results = {}
    for pair_id in sorted(grouped):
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
        n_a, n_b = len(arm_a), len(arm_b)
        pass_a, pass_b = sum(r["passed"] for r in arm_a), sum(r["passed"] for r in arm_b)
        ambiguity_a = sum(r["ambiguity"] for r in arm_a)
        ambiguity_b = sum(r["ambiguity"] for r in arm_b)

        a_time_ci = _median_ci(a_time)
        b_time_ci = _median_ci(b_time)
        time_ci = (
            b_time_ci[0] / a_time_ci[1],
            b_time_ci[1] / a_time_ci[0],
        )
        a_diff_ci = _median_ci(a_diff)
        b_diff_ci = _median_ci(b_diff)
        difficulty_ci = (
            b_diff_ci[0] - a_diff_ci[1],
            b_diff_ci[1] - a_diff_ci[0],
        )
        pass_ci = _difference_interval(pass_a, n_a, pass_b, n_b)
        ambiguity_ci = _difference_interval(ambiguity_a, n_a, ambiguity_b, n_b)

        time_point = (sorted(b_time)[(n_b - 1) // 2] + sorted(b_time)[n_b // 2]) / 2 / (
            (sorted(a_time)[(n_a - 1) // 2] + sorted(a_time)[n_a // 2]) / 2
        )
        difficulty_point = (
            (sorted(b_diff)[(n_b - 1) // 2] + sorted(b_diff)[n_b // 2]) / 2
            - (sorted(a_diff)[(n_a - 1) // 2] + sorted(a_diff)[n_a // 2]) / 2
        )
        pass_point = pass_b / n_b - pass_a / n_a
        ambiguity_point = ambiguity_b / n_b - ambiguity_a / n_a

        enough = min(n_a, n_b) >= min_per_arm
        time_ok = time_ci[0] >= 0.80 and time_ci[1] <= 1.25
        difficulty_ok = difficulty_ci[0] >= -1.0 and difficulty_ci[1] <= 1.0
        pass_ok = pass_ci[0] >= -0.10 and pass_ci[1] <= 0.10
        ambiguity_ok = ambiguity_ci[0] >= -0.10 and ambiguity_ci[1] <= 0.10
        cleared = enough and time_ok and difficulty_ok and pass_ok and ambiguity_ok

        results[pair_id] = {
            "status": "SCREEN_PASS" if cleared else "NOT_CLEARED",
            "n_a": n_a,
            "n_b": n_b,
            "minimum_per_arm_met": enough,
            "completion_time_median_ratio_b_over_a": time_point,
            "completion_time_ratio_95pct_distribution_free_ci": list(time_ci),
            "perceived_difficulty_median_difference_b_minus_a": difficulty_point,
            "perceived_difficulty_95pct_distribution_free_ci": list(difficulty_ci),
            "acceptance_pass_rate_difference_b_minus_a": pass_point,
            "acceptance_pass_rate_difference_95pct_wilson_ci": list(pass_ci),
            "ambiguity_rate_difference_b_minus_a": ambiguity_point,
            "ambiguity_rate_difference_95pct_wilson_ci": list(ambiguity_ci),
            "margins": {
                "time_ratio": [0.80, 1.25],
                "difficulty_difference": [-1.0, 1.0],
                "acceptance_pass_rate_difference": [-0.10, 0.10],
                "ambiguity_rate_difference": [-0.10, 0.10],
            },
            "checks": {
                "time": time_ok,
                "difficulty": difficulty_ok,
                "acceptance_pass_rate": pass_ok,
                "ambiguity_rate": ambiguity_ok,
            },
            "equivalence_cleared": cleared,
            "reason": None if cleared else (
                "one or more confidence intervals or sample-size checks did not meet "
                "the predeclared screen"
            ),
        }

    return {
        "schema_version": "1.1",
        "method": (
            "independent-arm distribution-free order-statistic intervals for medians; "
            "conservative Wilson score difference intervals for binary rates"
        ),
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
    parser.add_argument("--min-per-arm", type=int, default=20)
    args = parser.parse_args()

    with args.csv_path.open(newline="", encoding="utf-8") as handle:
        report = analyze_rows(csv.DictReader(handle), min_per_arm=args.min_per_arm)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "pairs": report["pairs"]}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
