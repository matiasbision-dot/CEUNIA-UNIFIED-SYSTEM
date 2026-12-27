#!/usr/bin/env python3
"""Evaluate CEUNIA metric observations without inventing missing values.

Input: JSON array of observations conforming to schemas/ceunia-metric-observation-v1.schema.json.
Output: JSON report. Ratio metrics are computed only when numerator and denominator exist
and denominator > 0. Non-ratio metrics require an explicit value. No composite score is
computed because the constructs have different units and require validated weighting.
"""
from __future__ import annotations
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

RATIO_METRICS = {
    "P-UTIL", "P-CAL", "P-ROB", "I-FUNC", "I-FRIC", "MP-REG", "MP-RES",
    "MP-PA", "S-DET", "S-VAL", "S-UTIL", "MS-OBS", "MS-LEARN",
    "OP-DET", "OP-EVAL", "OP-REAL", "EFICACIA", "EFICIENCIA", "RUMBO"
}

def evaluate_one(row):
    mid = row.get("metric_id")
    if mid not in RATIO_METRICS and mid != "MS-COST":
        return {"observation_id": row.get("observation_id"), "metric_id": mid,
                "status": "UNKNOWN", "reason": "metric_id_not_supported"}
    if mid == "MS-COST":
        value = row.get("value")
        if value is None:
            return {"observation_id": row.get("observation_id"), "metric_id": mid,
                    "status": "UNKNOWN", "reason": "explicit_value_missing"}
        return {"observation_id": row.get("observation_id"), "metric_id": mid,
                "status": "MEASURED", "value": value, "unit": row.get("unit")}
    n, d = row.get("numerator"), row.get("denominator")
    if n is None or d is None:
        return {"observation_id": row.get("observation_id"), "metric_id": mid,
                "status": "UNKNOWN", "reason": "numerator_or_denominator_missing"}
    if d == 0:
        return {"observation_id": row.get("observation_id"), "metric_id": mid,
                "status": "UNKNOWN", "reason": "zero_denominator"}
    if d < 0:
        return {"observation_id": row.get("observation_id"), "metric_id": mid,
                "status": "INVALID", "reason": "negative_denominator"}
    value = n / d
    return {"observation_id": row.get("observation_id"), "metric_id": mid,
            "status": "MEASURED", "value": value, "unit": row.get("unit"),
            "numerator": n, "denominator": d}

def evaluate(rows):
    results = [evaluate_one(r) for r in rows]
    grouped = defaultdict(list)
    for result in results:
        grouped[result["metric_id"]].append(result)
    summary = {}
    for metric_id, items in grouped.items():
        measured = [x["value"] for x in items if x["status"] == "MEASURED"]
        summary[metric_id] = {
            "observations": len(items),
            "measured": len(measured),
            "unknown": sum(x["status"] == "UNKNOWN" for x in items),
            "invalid": sum(x["status"] == "INVALID" for x in items),
            "mean": sum(measured) / len(measured) if measured else None,
            "aggregation_note": "descriptive_mean_only; compare only matched task, window, unit, method and baseline"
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
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))

if __name__ == "__main__":
    main()
