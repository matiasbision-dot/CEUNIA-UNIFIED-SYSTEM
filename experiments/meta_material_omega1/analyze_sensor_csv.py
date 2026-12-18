#!/usr/bin/env python3
"""Analyze ZEUNIA META-MATERIAL Ω1 CSV data. Standard library only; no hardware control."""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REQUIRED = {"timestamp_utc", "sample_id", "cycle", "phase", "strain", "resistance_ohm", "temperature_c"}
BASELINE_PHASES = {"baseline", "rest"}


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def number(value, field, rownum):
    try:
        x = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"Row {rownum}: invalid {field}={value!r}")
    if not math.isfinite(x):
        raise ValueError(f"Row {rownum}: non-finite {field}")
    return x


def parse_timestamp(value, rownum):
    raw = (value or "").strip()
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError(f"Row {rownum}: invalid timestamp_utc={value!r}; use ISO-8601")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"Row {rownum}: timestamp_utc must include a timezone")
    if parsed.utcoffset().total_seconds() != 0:
        raise ValueError(f"Row {rownum}: timestamp_utc must be UTC (Z or +00:00)")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def linear_fit(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    xm, ym = sum(xs) / n, sum(ys) / n
    den = sum((x - xm) ** 2 for x in xs)
    if den == 0:
        return None
    slope = sum((x - xm) * (y - ym) for x, y in zip(xs, ys)) / den
    intercept = ym - slope * xm
    rmse = math.sqrt(sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys)) / n)
    return {"slope_ohm_per_strain": slope, "intercept_ohm": intercept, "rmse_ohm": rmse}


def analyze(path):
    groups = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
        for i, row in enumerate(reader, start=2):
            sid = (row.get("sample_id") or "").strip()
            phase = (row.get("phase") or "").strip().lower()
            if not sid or not phase:
                raise ValueError(f"Row {i}: sample_id and phase are required")
            try:
                cycle = int(row["cycle"])
            except (TypeError, ValueError):
                raise ValueError(f"Row {i}: cycle must be an integer")
            if cycle < 0:
                raise ValueError(f"Row {i}: cycle must be >= 0")
            resistance = number(row["resistance_ohm"], "resistance_ohm", i)
            if resistance <= 0:
                raise ValueError(f"Row {i}: resistance must be > 0")
            groups[sid].append({
                "timestamp_utc": parse_timestamp(row["timestamp_utc"], i),
                "cycle": cycle,
                "phase": phase,
                "strain": number(row["strain"], "strain", i),
                "resistance_ohm": resistance,
                "temperature_c": number(row["temperature_c"], "temperature_c", i),
            })
    if not groups:
        raise ValueError("CSV contains no observations")

    output = {}
    for sid, rows in sorted(groups.items()):
        rows.sort(key=lambda r: (r["cycle"], r["timestamp_utc"]))
        baseline = [r["resistance_ohm"] for r in rows if r["phase"] in BASELINE_PHASES]
        if not baseline:
            raise ValueError(f"Sample {sid!r}: explicit baseline/rest observations are required")
        r0 = sum(baseline) / len(baseline)
        rel = [(r["resistance_ohm"] - r0) / r0 for r in rows]
        cycles = []
        for c in sorted({r["cycle"] for r in rows}):
            cr = [r for r in rows if r["cycle"] == c]
            load = [r["resistance_ohm"] for r in cr if r["phase"] == "loading"]
            unload = [r["resistance_ohm"] for r in cr if r["phase"] == "unloading"]
            cycles.append({
                "cycle": c,
                "observations": len(cr),
                "mean_loading_ohm": sum(load) / len(load) if load else None,
                "mean_unloading_ohm": sum(unload) / len(unload) if unload else None,
            })
        fit = linear_fit([r["strain"] for r in rows], rel)
        temps = [r["temperature_c"] for r in rows]
        output[sid] = {
            "observations": len(rows),
            "cycles": len(cycles),
            "baseline_ohm": r0,
            "baseline_observations": len(baseline),
            "relative_change_min": min(rel),
            "relative_change_max": max(rel),
            "temperature_c_min": min(temps),
            "temperature_c_max": max(temps),
            "exploratory_linear_fit": fit,
            "cycle_summary": cycles,
            "limitations": [
                "Descriptive analysis only.",
                "Rows are not independent replicates.",
                "No causal temperature correction or formal hysteresis index is inferred.",
                "A single linear fit may be invalid for nonlinear/path-dependent response.",
            ],
        }
    return {
        "schema": "ZEUNIA_META_MATERIAL_OMEGA1_ANALYSIS_V0_2",
        "input_file": path.name,
        "input_sha256": sha256_file(path),
        "sample_count": len(output),
        "samples": output,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv_file", type=Path)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    result = json.dumps(analyze(a.csv_file), indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    if a.output:
        a.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
