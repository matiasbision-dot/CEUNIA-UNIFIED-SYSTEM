#!/usr/bin/env python3
"""Evaluate CEUNIA metric observations without inventing missing values.

Input: JSON array of observations conforming to the metric observation contract.
Output: JSON report. No composite score is computed because metric families have
different units and require independently validated, preregistered weighting.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

RATIO_METRICS = {
    "P-UTIL", "P-CAL", "P-ROB", "I-FUNC", "I-FRIC", "MP-REG", "MP-RES",
    "MP-PA", "S-DET", "S-VAL", "S-UTIL", "MS-OBS", "MS-LEARN",
    "OP-DET", "OP-EVAL", "OP-REAL", "EFICACIA", "EFICIENCIA", "RUMBO"
}


def _finite_number(value: object) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def evaluate_one(row: object) -> dict:
    if not isinstance(row, dict):
        return {"observation_id": None, "metric_id": None,
                "status": "INVALID", "reason": "observation_must_be_object"}

    mid = row.get("metric_id")
    observation_id = row.get("observation_id")
    if mid not in RATIO_METRICS and mid != "MS-COST":
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "UNKNOWN", "reason": "metric_id_not_supported"}

    if mid == "MS-COST":
        value = row.get("value")
        if value is None:
            return {"observation_id": observation_id, "metric_id": mid,
                    "status": "UNKNOWN", "reason": "explicit_value_missing"}
        if not _finite_number(value):
            return {"observation_id": observation_id, "metric_id": mid,
                    "status": "INVALID", "reason": "value_must_be_finite_number"}
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "MEASURED", "value": value, "unit": row.get("unit")}

    n, d = row.get("numerator"), row.get("denominator")
    if n is None or d is None:
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "UNKNOWN", "reason": "numerator_or_denominator_missing"}
    if not _finite_number(n) or not _finite_number(d):
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "INVALID", "reason": "numerator_and_denominator_must_be_finite_numbers"}
    if d == 0:
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "UNKNOWN", "reason": "zero_denominator"}
    if d < 0:
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "INVALID", "reason": "negative_denominator"}
    if n < 0:
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "INVALID", "reason": "negative_numerator"}
    if n > d:
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "INVALID", "reason": "ratio_numerator_exceeds_denominator"}
    required_context = ("family", "unit", "window", "task_id", "baseline_id", "method_version", "timestamp", "evidence_refs")
    missing_context = [key for key in required_context if row.get(key) in (None, "", [])]
    if missing_context:
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "INVALID", "reason": "missing_comparability_context", "fields": missing_context}

    value = n / d
    if not math.isfinite(value):
        return {"observation_id": observation_id, "metric_id": mid,
                "status": "INVALID", "reason": "computed_value_not_finite"}
    return {"observation_id": observation_id, "metric_id": mid,
            "status": "MEASURED", "value": value, "unit": row.get("unit"),
            "numerator": n, "denominator": d,
            "comparability_key": "|".join(str(row[k]) for k in ("family", "unit", "window", "task_id", "baseline_id", "method_version"))}


def evaluate(rows: list) -> dict:
    results = [evaluate_one(row) for row in rows]
    grouped = defaultdict(list)
    for result in results:
        grouped[result["metric_id"]].append(result)
    summary = {}
    for metric_id, items in grouped.items():
        strata = defaultdict(list)
        for item in items:
            strata[item.get("comparability_key", "unstratified")].append(item)
        measured = [x["value"] for x in items if x["status"] == "MEASURED"]
        summary[metric_id] = {
            "observations": len(items),
            "measured": len(measured),
            "unknown": sum(x["status"] == "UNKNOWN" for x in items),
            "invalid": sum(x["status"] == "INVALID" for x in items),
            "mean": None,
            "aggregation_note": "cross-observation mean suppressed; aggregate only within identical task, window, unit, method, baseline and family",
            "comparable_groups": len(strata)
        }
    return {
        "schema_version": "ceunia-metric-report-v1",
        "status": "MEASURED" if any(x["status"] == "MEASURED" for x in results) else "UNKNOWN",
        "composite_score": None,
        "composite_score_reason": "No validated common scale or preregistered weights; preserve metric families separately.",
        "results": results,
        "summary": summary
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        rows = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            raise ValueError("input must be a JSON array")
        report = evaluate(rows)
        rendered = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
