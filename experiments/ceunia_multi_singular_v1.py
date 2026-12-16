"""
CEUNIA Ω · MULTI-SINGULAR v1.0
Experimento sintético reproducible de intercambio de evidencia entre singulares.

ALCANCE:
- Simulación computacional didáctica, no experimento con personas ni cerebros.
- No demuestra conciencia ni una capacidad general emergente.
- Evalúa si el intercambio de memorias/evidencias mejora una tarea sintética
  frente a singulares aislados y frente a un control sin intercambio.
- Usa únicamente biblioteca estándar de Python.

RECUPERACIÓN:
- Fuente archivada: ceunia_multi_singular_v1.py
- Fecha de creación/registro en biblioteca: 2026-11-25
- SHA-256 del original archivado: 72c9fceb7c6ccd8a38fd130d77ba6a2d6eea204106d87a8595814dc9f0481e69
- Esta copia se incorpora para preservación y versionado; mantener atribución y
  comparar hashes con el original archivado cuando esté disponible.
"""

from __future__ import annotations
import argparse, hashlib, json, random, statistics
from collections import Counter
from dataclasses import dataclass, field
from typing import Any

EPISTEMIC_LABELS = {
    "HECHO", "DEFINICION", "HIPOTESIS", "INTERPRETACION_GENERATIVA"
}


@dataclass
class Evidence:
    item_id: str
    x: tuple[int, ...]
    y: int
    source_singular: str
    epistemic_status: str = "HECHO"
    confidence: float = 1.0


@dataclass
class Singular:
    singular_id: str
    perspective: str
    criteria: dict[str, Any] = field(default_factory=dict)
    memory: dict[str, Evidence] = field(default_factory=dict)
    hypotheses: list[str] = field(default_factory=list)
    uncertainty: dict[str, float] = field(default_factory=dict)
    decisions: list[dict[str, Any]] = field(default_factory=list)
    interpretations: list[dict[str, Any]] = field(default_factory=list)
    evidence_log: list[dict[str, Any]] = field(default_factory=list)
    changes_of_criterion: list[dict[str, Any]] = field(default_factory=list)

    def observe(self, examples: list[Evidence]) -> None:
        for e in examples:
            self.memory[e.item_id] = e
            self.evidence_log.append({
                "item_id": e.item_id, "status": e.epistemic_status,
                "source": e.source_singular
            })

    def predict(self, x: tuple[int, ...]) -> int:
        if not self.memory:
            return 0
        ranked = sorted(
            self.memory.values(),
            key=lambda e: (sum(a != b for a, b in zip(e.x, x)), e.item_id)
        )[:5]
        votes = Counter(e.y for e in ranked)
        return 1 if votes[1] > votes[0] else 0

    def revise_criterion(self, incoming: list[Evidence], round_id: int) -> int:
        before = len(self.memory)
        added = 0
        for e in incoming:
            if e.item_id not in self.memory and e.epistemic_status == "HECHO":
                self.memory[e.item_id] = e
                self.evidence_log.append({
                    "item_id": e.item_id, "status": e.epistemic_status,
                    "source": e.source_singular
                })
                added += 1
        if added:
            self.changes_of_criterion.append({
                "round": round_id,
                "change": "ampliacion_de_memoria_con_evidencia_compartida",
                "memory_before": before, "memory_after": len(self.memory),
                "reason": "nueva evidencia identificable y no duplicada"
            })
        return added


def target(x: tuple[int, ...]) -> int:
    return int((x[0] and x[1]) or (x[2] and not x[3]) or (x[4] == x[5]))


def make_dataset(seed: int, n: int, prefix: str) -> list[Evidence]:
    rng = random.Random(seed)
    data = []
    for i in range(n):
        x = tuple(rng.randint(0, 1) for _ in range(6))
        data.append(Evidence(
            item_id=f"{prefix}-{i}", x=x, y=target(x),
            source_singular="dataset_generator", epistemic_status="HECHO"
        ))
    return data


def accuracy(s: Singular, data: list[Evidence]) -> float:
    if not data:
        return 0.0
    return sum(s.predict(e.x) == e.y for e in data) / len(data)


def run_seed(seed: int, train_n: int = 240, test_n: int = 400,
             n_singulars: int = 4) -> dict[str, Any]:
    train = make_dataset(seed * 1009 + 17, train_n, f"tr{seed}")
    test = make_dataset(seed * 1013 + 29, test_n, f"te{seed}")
    rng = random.Random(seed * 2027 + 3)
    shuffled = train[:]
    rng.shuffle(shuffled)
    partitions = [shuffled[i::n_singulars] for i in range(n_singulars)]

    singulars = []
    for i, part in enumerate(partitions):
        s = Singular(
            singular_id=f"S{i+1}",
            perspective=["estructura", "casos_limite", "relaciones",
                         "variabilidad"][i % 4],
            criteria={"neighbor_count": 5, "evidence_policy": "HECHO_only"}
        )
        s.observe(part)
        s.hypotheses.append(
            "la evidencia local puede no cubrir todo el espacio"
        )
        singulars.append(s)

    individual = [accuracy(s, test) for s in singulars]
    best_individual = max(individual)
    isolated_mean = statistics.mean(individual)

    for receiver in singulars:
        incoming = [
            e for donor in singulars if donor is not receiver
            for e in donor.memory.values()
        ]
        receiver.revise_criterion(incoming, round_id=1)

    shared_scores = [accuracy(s, test) for s in singulars]
    shared_mean = statistics.mean(shared_scores)

    central = Singular("CENTRAL", "referencia_pooled")
    central.observe(train)
    central_score = accuracy(central, test)

    placebo_train = []
    placebo_rng = random.Random(seed * 3037 + 11)
    for e in train:
        placebo_train.append(Evidence(
            item_id=e.item_id + "-p", x=e.x,
            y=placebo_rng.randint(0, 1),
            source_singular=e.source_singular,
            epistemic_status="HECHO"
        ))
    placebo = Singular("PLACEBO", "etiquetas_aleatorias")
    placebo.observe(placebo_train)
    placebo_score = accuracy(placebo, test)

    def transfer_target(x):
        return int((x[0] and not x[1]) or (x[2] and x[3]) or (x[4] == x[5]))

    transfer_rng = random.Random(seed * 4051 + 7)
    transfer_train = []
    for i in range(160):
        x = tuple(transfer_rng.randint(0, 1) for _ in range(6))
        transfer_train.append(Evidence(
            item_id=f"xf{seed}-{i}", x=x, y=transfer_target(x),
            source_singular="transfer_generator"
        ))
    transfer_test = []
    for i in range(300):
        x = tuple(transfer_rng.randint(0, 1) for _ in range(6))
        transfer_test.append(Evidence(
            item_id=f"xt{seed}-{i}", x=x, y=transfer_target(x),
            source_singular="transfer_generator"
        ))
    transfer_s = Singular("TRANSFER", "transfer")
    transfer_s.observe(transfer_train)
    transfer_score = accuracy(transfer_s, transfer_test)

    return {
        "seed": seed,
        "isolated_mean_accuracy": isolated_mean,
        "best_individual_accuracy": best_individual,
        "shared_mean_accuracy": shared_mean,
        "central_pooled_accuracy": central_score,
        "placebo_accuracy": placebo_score,
        "secondary_domain_accuracy": transfer_score,
        "shared_gain_vs_isolated": shared_mean - isolated_mean,
        "shared_gain_vs_best_individual": shared_mean - best_individual,
        "shared_gain_vs_central": shared_mean - central_score,
        "criterion_changes": sum(len(s.changes_of_criterion) for s in singulars),
        "shared_memory_sizes": [len(s.memory) for s in singulars],
        "epistemic_policy": "HECHO_only",
        "test_data_shared": False
    }


def bootstrap_ci(values: list[float], seed: int = 77, reps: int = 3000):
    rng = random.Random(seed)
    means = []
    for _ in range(reps):
        sample = [values[rng.randrange(len(values))] for _ in values]
        means.append(statistics.mean(sample))
    means.sort()
    return [means[int(0.025 * reps)], means[min(reps-1, int(0.975 * reps))]]


def run_experiment(seeds: int = 32) -> dict[str, Any]:
    rows = [run_seed(i) for i in range(seeds)]
    fields = [
        "isolated_mean_accuracy", "best_individual_accuracy",
        "shared_mean_accuracy", "central_pooled_accuracy",
        "placebo_accuracy", "secondary_domain_accuracy",
        "shared_gain_vs_isolated", "shared_gain_vs_best_individual",
        "shared_gain_vs_central"
    ]
    summary = {}
    for field_name in fields:
        vals = [r[field_name] for r in rows]
        summary[field_name] = {
            "mean": statistics.mean(vals),
            "sd": statistics.stdev(vals) if len(vals) > 1 else 0.0,
            "bootstrap_95_ci": bootstrap_ci(vals)
        }
    wins = sum(r["shared_gain_vs_isolated"] > 0 for r in rows)
    return {
        "experiment": "CEUNIA_OMEGA_MULTI_SINGULAR_v1.0",
        "scope": "synthetic_protocol_simulation",
        "seeds": seeds,
        "singulars_per_seed": 4,
        "train_examples_per_seed": 240,
        "test_examples_per_seed": 400,
        "secondary_domain_train_examples": 160,
        "secondary_domain_test_examples": 300,
        "summary": summary,
        "wins_shared_vs_isolated": wins,
        "win_rate_shared_vs_isolated": wins / seeds,
        "total_criterion_changes": sum(r["criterion_changes"] for r in rows),
        "rows": rows,
        "limitations": [
            "Datos sintéticos generados por una regla conocida.",
            "KNN y memoria de ejemplos son mecanismos de referencia simples.",
            "No se demuestra conciencia, subjetividad ni inteligencia general.",
            "La ventaja frente a singulares aislados puede deberse al mayor volumen de datos compartidos.",
            "La comparación centralizada permite medir si compartir supera o solo iguala el acceso pooled.",
            "No sustituye validación con tareas reales, preregistro ni replicación independiente."
        ]
    }


def self_tests():
    x = (1, 1, 0, 1, 1, 1)
    assert target(x) == 1
    assert target(x) == target(x)
    e = Evidence("a", (0, 0, 0, 0, 0, 0), 1, "S1")
    s = Singular("S1", "test")
    s.observe([e])
    added = s.revise_criterion([e], 1)
    assert added == 0 and len(s.memory) == 1
    e2 = Evidence("b", (1, 1, 1, 1, 1, 1), 1, "S2")
    assert s.revise_criterion([e2], 2) == 1
    assert len(s.memory) == 2
    e3 = Evidence("c", (1, 0, 1, 0, 1, 0), 0, "S2", "HIPOTESIS")
    assert s.revise_criterion([e3], 3) == 0
    assert 0 <= accuracy(s, [e, e2]) <= 1
    before = len(s.memory)
    _ = accuracy(s, [e3])
    assert len(s.memory) == before
    return {"self_tests": 6, "status": "PASS"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=32)
    parser.add_argument("--output", default="CEUNIA_MULTI_SINGULAR_v1_resultados.json")
    args = parser.parse_args()
    tests = self_tests()
    result = run_experiment(args.seeds)
    result["tests"] = tests
    canonical = json.dumps(result, sort_keys=True, ensure_ascii=False).encode("utf-8")
    result["sha256_payload_without_hash"] = hashlib.sha256(canonical).hexdigest()
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "experiment": result["experiment"],
        "tests": tests,
        "seeds": result["seeds"],
        "wins": result["wins_shared_vs_isolated"],
        "win_rate": result["win_rate_shared_vs_isolated"],
        "summary": result["summary"],
        "sha256": result["sha256_payload_without_hash"],
        "output": args.output
    }, ensure_ascii=False, indent=2))
