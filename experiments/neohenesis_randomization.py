#!/usr/bin/env python3
"""Genera un calendario contrabalanceado; no crea datos ni participantes reales."""
from __future__ import annotations

import argparse
import csv
import hashlib
import random
from pathlib import Path

CONDITIONS = ("H", "I", "HC", "NEO")
VARIANTS = ("A", "B", "C", "D")
TASKS = tuple(f"T{i:02d}" for i in range(1, 9))
# Cuadrado de Williams para balancear posición y arrastre de primer orden.
WILLIAMS = (
    ("H", "I", "NEO", "HC"),
    ("I", "HC", "H", "NEO"),
    ("HC", "NEO", "I", "H"),
    ("NEO", "H", "HC", "I"),
)


def build_schedule(participant_count: int = 12, seed: int = 20261209) -> list[dict]:
    if participant_count < 4 or participant_count % 4:
        raise ValueError("participant_count debe ser múltiplo de 4 y al menos 4.")
    rng = random.Random(seed)
    sequence_assignment = {}
    variant_assignment = {}
    for task_index in range(len(TASKS)):
        sequences = [i for i in range(4) for _ in range(participant_count // 4)]
        offsets = [i for i in range(4) for _ in range(participant_count // 4)]
        rng.shuffle(sequences)
        rng.shuffle(offsets)
        for p_index in range(participant_count):
            sequence_assignment[(p_index, task_index)] = sequences[p_index]
            variant_assignment[(p_index, task_index)] = offsets[p_index]
    rows = []
    for p_index in range(participant_count):
        participant = f"P{p_index + 1:02d}"
        task_order = list(enumerate(TASKS))
        rng.shuffle(task_order)
        for order_index, (task_index, task_id) in enumerate(task_order):
            session_index = 1 if order_index < 3 else 2 if order_index < 6 else 3
            sequence = WILLIAMS[sequence_assignment[(p_index, task_index)]]
            variant_offset = variant_assignment[(p_index, task_index)]
            for position, condition in enumerate(sequence, start=1):
                condition_index = CONDITIONS.index(condition)
                variant = VARIANTS[(condition_index + variant_offset) % 4]
                rows.append({
                    "participant_id": participant,
                    "task_id": task_id,
                    "task_variant_id": f"{task_id}-{variant}",
                    "session_index": session_index,
                    "condition": condition,
                    "condition_order_position": position,
                    "randomization_seed": seed,
                })
    return rows


def validate_schedule(rows: list[dict], participant_count: int) -> None:
    expected = participant_count * len(TASKS) * len(CONDITIONS)
    if len(rows) != expected:
        raise AssertionError(f"Filas esperadas {expected}, obtenidas {len(rows)}")
    seen = set()
    by_block = {}
    position_counts = {(c, p): 0 for c in CONDITIONS for p in range(1, 5)}
    for row in rows:
        key = (row["participant_id"], row["task_id"], row["condition"])
        if key in seen:
            raise AssertionError(f"Asignación duplicada: {key}")
        seen.add(key)
        block = (row["participant_id"], row["task_id"])
        by_block.setdefault(block, []).append(row)
        position_counts[(row["condition"], row["condition_order_position"])] += 1
    for block, items in by_block.items():
        if len(items) != 4 or {x["condition"] for x in items} != set(CONDITIONS):
            raise AssertionError(f"Bloque incompleto: {block}")
        if {x["task_variant_id"] for x in items} != {f"{block[1]}-{v}" for v in VARIANTS}:
            raise AssertionError(f"Variantes no únicas/completas: {block}")
    expected_per_cell = participant_count * len(TASKS) // 4
    if any(value != expected_per_cell for value in position_counts.values()):
        raise AssertionError(f"Contrabalanceo de posiciones incorrecto: {position_counts}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--participants", type=int, default=12)
    parser.add_argument("--seed", type=int, default=20261209)
    parser.add_argument("--output", type=Path, default=Path("/tmp/neohenesis_randomization.csv"))
    args = parser.parse_args()
    rows = build_schedule(args.participants, args.seed)
    validate_schedule(rows, args.participants)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(args.output.read_bytes()).hexdigest()
    print(f"rows={len(rows)} participants={args.participants} seed={args.seed}")
    print(f"sha256={digest}")
    print(f"output={args.output}")


if __name__ == "__main__":
    main()
