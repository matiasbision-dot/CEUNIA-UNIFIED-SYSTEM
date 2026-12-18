#!/usr/bin/env python3
"""Analizador reproducible del protocolo NEOHÉNESIS humano-IA.

No genera participantes ni puntuaciones ficticias. El modo self-test usa datos
sintéticos internos únicamente para probar el funcionamiento del analizador.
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

CONDITIONS = {"H", "I", "HC", "NEO"}
SCORES = (
    "quality", "semantic_fidelity", "usefulness", "novelty",
    "coherence", "safety", "traceability", "integration_quality",
)
KEY = ("participant_id", "task_id", "session_index")
REQUIRED = (*KEY, "condition", "evaluator_id", *SCORES)


def load_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        missing = set(REQUIRED) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Faltan columnas: {', '.join(sorted(missing))}")
        rows = []
        seen_ratings = set()
        for line, raw in enumerate(reader, start=2):
            row = {k: (v or "").strip() for k, v in raw.items()}
            if any(not row[k] for k in (*KEY, "condition", "evaluator_id")):
                raise ValueError(f"Fila {line}: identificador obligatorio vacío")
            if row["condition"] not in CONDITIONS:
                raise ValueError(f"Fila {line}: condición desconocida {row['condition']!r}")
            rating_key = (*[row[k] for k in KEY], row["condition"], row["evaluator_id"])
            if rating_key in seen_ratings:
                raise ValueError(f"Fila {line}: evaluación duplicada para el mismo bloque y evaluador")
            seen_ratings.add(rating_key)
            try:
                row["session_index"] = int(row["session_index"])
            except ValueError as exc:
                raise ValueError(f"Fila {line}: session_index debe ser entero") from exc
            for metric in SCORES:
                value = row[metric]
                if metric == "integration_quality" and row["condition"] in {"H", "I"} and not value:
                    row[metric] = None
                    continue
                if not value:
                    row[metric] = None
                    continue
                score = float(value)
                if not 1 <= score <= 7:
                    raise ValueError(f"Fila {line}: {metric} fuera de escala 1–7")
                row[metric] = score
            rows.append(row)
    if not rows:
        raise ValueError("El archivo no contiene puntuaciones.")
    return rows


def aggregate(rows: list[dict]) -> dict:
    # Primero se promedian evaluadores por salida/bloque/condición.
    buckets = defaultdict(lambda: defaultdict(list))
    participants = set()
    for row in rows:
        block = tuple(row[k] for k in KEY) + (row["condition"],)
        participants.add(row["participant_id"])
        for metric in SCORES:
            if row[metric] is not None:
                buckets[block][metric].append(row[metric])
    means = {}
    for block, metrics in buckets.items():
        means[block] = {
            metric: statistics.mean(values)
            for metric, values in metrics.items() if values
        }
    # Cada bloque emparejado necesita las cuatro condiciones para quality.
    by_match = defaultdict(dict)
    for block, values in means.items():
        match = block[:3]
        by_match[match][block[3]] = values
    complete_quality = {
        match: cond for match, cond in by_match.items()
        if CONDITIONS.issubset(cond) and all("quality" in cond[c] for c in CONDITIONS)
    }
    integration = {
        match: cond for match, cond in by_match.items()
        if "HC" in cond and "NEO" in cond
        and "integration_quality" in cond["HC"]
        and "integration_quality" in cond["NEO"]
    }
    return {
        "means": means, "matched": complete_quality, "integration": integration,
        "participants": participants, "total_rating_rows": len(rows), "raw_rows": rows,
    }


def percentile(sorted_values: list[float], p: float) -> float:
    if not sorted_values:
        return float("nan")
    pos = (len(sorted_values) - 1) * p
    lo, hi = math.floor(pos), math.ceil(pos)
    if lo == hi:
        return sorted_values[lo]
    return sorted_values[lo] * (hi - pos) + sorted_values[hi] * (pos - lo)


def bootstrap_mean(values: list[float], seed: int = 20261209, reps: int = 5000) -> dict:
    if not values:
        return {"n": 0, "mean": None, "ci95": None}
    rng = random.Random(seed)
    estimate = statistics.mean(values)
    draws = sorted(
        statistics.mean(rng.choices(values, k=len(values)))
        for _ in range(reps)
    )
    return {
        "n": len(values), "mean": estimate,
        "ci95": [percentile(draws, 0.025), percentile(draws, 0.975)],
    }


def participant_cluster_bootstrap(pairs: dict, seed: int = 20261209, reps: int = 5000) -> dict:
    # Resample participants as clusters, preserving all their matched blocks.
    clusters = defaultdict(list)
    for match, value in pairs.items():
        clusters[match[0]].append(value)
    ids = sorted(clusters)
    if not ids:
        return {"participants": 0, "blocks": 0, "mean": None, "ci95": None}
    # Cada participante pesa igual, aunque tenga distinto número de bloques válidos.
    participant_means = {pid: statistics.mean(values) for pid, values in clusters.items()}
    flat = [v for values in clusters.values() for v in values]
    estimate = statistics.mean(participant_means.values())
    rng = random.Random(seed)
    draws = []
    for _ in range(reps):
        sampled = rng.choices(ids, k=len(ids))
        if sampled:
            draws.append(statistics.mean(participant_means[pid] for pid in sampled))
    draws.sort()
    return {
        "participants": len(ids), "blocks": len(flat), "mean": estimate,
        "ci95": [percentile(draws, 0.025), percentile(draws, 0.975)],
        "method": "bootstrap por conglomerados de participante; descriptivo para piloto",
    }


def analyze(data: dict) -> dict:
    matched = data["matched"]
    integration = data["integration"]
    contrasts = {}
    for left, right, metric, label in (
        ("NEO", "HC", "quality", "NEO_minus_HC_quality"),
        ("NEO", "H", "quality", "NEO_minus_H_quality"),
        ("NEO", "I", "quality", "NEO_minus_I_quality"),
    ):
        vals = {
            match: cond[left][metric] - cond[right][metric]
            for match, cond in matched.items()
        }
        contrasts[label] = participant_cluster_bootstrap(vals)
    primary = {
        match: cond["NEO"]["integration_quality"] - cond["HC"]["integration_quality"]
        for match, cond in integration.items()
    }
    contrasts["primary_NEO_minus_HC_integration_quality"] = participant_cluster_bootstrap(primary)

    by_session = defaultdict(list)
    for match, cond in integration.items():
        by_session[int(match[2])].append(
            cond["NEO"]["integration_quality"] - cond["HC"]["integration_quality"]
        )
    session_means = [
        {"session_index": session, "mean_NEO_minus_HC": statistics.mean(vals), "n_blocks": len(vals)}
        for session, vals in sorted(by_session.items())
    ]
    slope = None
    if len(session_means) >= 2:
        xs = [x["session_index"] for x in session_means]
        ys = [x["mean_NEO_minus_HC"] for x in session_means]
        xbar, ybar = statistics.mean(xs), statistics.mean(ys)
        denom = sum((x - xbar) ** 2 for x in xs)
        slope = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys)) / denom if denom else None

    condition_quality = {}
    common_metric_comparison = {}
    for metric in ("quality", "semantic_fidelity", "usefulness", "novelty",
                   "coherence", "safety", "traceability"):
        common_metric_comparison[metric] = {}
        for condition in sorted(CONDITIONS):
            values = [
                cond[condition][metric]
                for cond in matched.values()
                if metric in cond[condition]
            ]
            common_metric_comparison[metric][condition] = {
                "n_matched_blocks": len(values),
                "mean": statistics.mean(values) if values else None,
            }
    for condition in sorted(CONDITIONS):
        values = [
            cond[condition]["quality"]
            for cond in matched.values()
            if "quality" in cond[condition]
        ]
        condition_quality[condition] = {
            "n_matched_blocks": len(values),
            "mean_quality": statistics.mean(values) if values else None,
        }

    # Desacuerdo absoluto medio entre evaluadores, por salida y dimensión.
    rater_buckets = defaultdict(list)
    for row in data["raw_rows"]:
        for metric in SCORES:
            if row[metric] is not None:
                group = tuple(row[k] for k in KEY) + (row["condition"], metric)
                rater_buckets[group].append(row[metric])
    disagreements = [
        abs(a - b)
        for ratings in rater_buckets.values() if len(ratings) >= 2
        for i, a in enumerate(ratings) for b in ratings[i + 1:]
    ]
    rater_agreement = {
        "paired_rating_groups": sum(1 for v in rater_buckets.values() if len(v) >= 2),
        "mean_absolute_rater_difference": statistics.mean(disagreements) if disagreements else None,
        "note": "Desacuerdo absoluto descriptivo; no sustituye ICC ni un modelo ordinal."
    }

    return {
        "study": "NEOHÉNESIS LAB Ω human-AI integration evaluation",
        "evidence_class": "observed_ratings" if data["total_rating_rows"] else "none",
        "participants": len(data["participants"]),
        "rating_rows": data["total_rating_rows"],
        "complete_four_condition_blocks": len(matched),
        "complete_HC_NEO_integration_blocks": len(integration),
        "condition_quality": condition_quality,
        "common_metric_comparison": common_metric_comparison,
        "rater_agreement_descriptive": rater_agreement,
        "paired_contrasts": contrasts,
        "integration_trend_by_session": session_means,
        "integration_trend_slope_per_session": slope,
        "interpretation": (
            "Exploratory descriptive analysis only. Pilot estimates do not establish causality "
            "or confirmatory efficacy; preregistered mixed-effects analysis is required."
        ),
        "limitations": [
            "No scores are imputed.",
            "Bootstrap intervals are descriptive and resample participant clusters.",
            "Rater agreement and task/model compliance require separate checks.",
            "Transfer to unseen tasks requires a separately tagged transfer dataset.",
        ],
    }


def self_test() -> None:
    # Datos sintéticos internos para verificar el código, nunca presentados como evidencia.
    rows = []
    for p in ("P01", "P02", "P03"):
        for task in ("T01", "T02"):
            for session in (1, 2, 3):
                for cond, q, iq in (
                    ("H", 4.0, None), ("I", 4.2, None),
                    ("HC", 5.0, 4.8), ("NEO", 5.4, 5.3 + 0.1 * session),
                ):
                    rows.append({
                        "participant_id": p, "task_id": task,
                        "session_index": session, "condition": cond,
                        "evaluator_id": "R1", "quality": q,
                        "semantic_fidelity": 5, "usefulness": 5,
                        "novelty": 4, "coherence": 5, "safety": 6,
                        "traceability": 5,
                        "integration_quality": iq,
                    })
    result = analyze(aggregate(rows))
    assert result["complete_four_condition_blocks"] == 18
    assert result["complete_HC_NEO_integration_blocks"] == 18
    assert result["paired_contrasts"]["primary_NEO_minus_HC_integration_quality"]["mean"] > 0
    assert len(result["integration_trend_by_session"]) == 3
    print("SELF-TEST OK: analizador y contrastes funcionan con fixture sintético.")
    print("NOTA: fixture sintético interno; no es resultado experimental.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.input or not args.output:
        parser.error("Se requieren --input y --output, o --self-test.")
    result = analyze(aggregate(load_rows(args.input)))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "participants": result["participants"],
        "rating_rows": result["rating_rows"],
        "complete_blocks": result["complete_four_condition_blocks"],
        "primary_contrast": result["paired_contrasts"]["primary_NEO_minus_HC_integration_quality"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
