"""CEUNIA MetaCode Ω 2.0: evidence-aware evolution registry.

Reported results remain reported until independently reproduced and audited.
This module validates record structure; it does not validate source truth.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any, Mapping


SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
SCHEMA_VERSION = "CEUNIA-CER-EVOLUTION-2.0"


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def _number(value: Any, field: str, *, minimum: float | None = None,
            strict: bool = False) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{field} debe ser numérico, no booleano")
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field} debe ser un número finito") from None
    if not math.isfinite(result):
        raise ValueError(f"{field} debe ser un número finito")
    if minimum is not None and (result <= minimum if strict else result < minimum):
        op = ">" if strict else ">="
        raise ValueError(f"{field} debe ser {op} {minimum}")
    return result


def _validate_hashes(value: Any, field: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"{field} debe ser una lista")
    normalized = []
    for item in value:
        if not isinstance(item, str) or not SHA256_RE.fullmatch(item):
            raise ValueError(f"{field} debe contener SHA-256 hexadecimales de 64 caracteres")
        normalized.append(item.lower())
    return normalized


def _validate_configurations(report: Mapping[str, Any]) -> tuple[int | None, int | None]:
    passed = report.get("configurations_passed")
    total = report.get("configurations_total")
    for name, value in (("configurations_passed", passed), ("configurations_total", total)):
        if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 0):
            raise ValueError(f"{name} debe ser un entero >= 0")
    if (passed is None) != (total is None):
        raise ValueError("configurations_passed y configurations_total deben informarse juntos")
    if total is not None and (total == 0 or passed > total):
        raise ValueError("configuraciones: total debe ser > 0 y passed no puede superar total")
    return passed, total


def _reproduction_metadata_complete(reproduction: Any) -> bool:
    if not isinstance(reproduction, Mapping):
        return False
    artifacts = reproduction.get("artifacts")
    return bool(
        isinstance(reproduction.get("protocol_id"), str) and reproduction["protocol_id"].strip()
        and isinstance(reproduction.get("independent_reviewer"), str) and reproduction["independent_reviewer"].strip()
        and isinstance(reproduction.get("run_id"), str) and reproduction["run_id"].strip()
        and isinstance(artifacts, list) and artifacts
        and all(
            isinstance(item, Mapping)
            and isinstance(item.get("path"), str) and item["path"].strip()
            and isinstance(item.get("sha256"), str) and SHA256_RE.fullmatch(item["sha256"])
            for item in artifacts
        )
    )


@dataclass(frozen=True)
class EvolutionDecision:
    experiment_id: str
    domain: str
    status: str
    point_albedrio: str
    metrics: dict[str, Any]
    evidence_grade: str
    next_action: str
    limitations: list[str]
    record_hash: str


def evaluate_experiment(report: Mapping[str, Any]) -> EvolutionDecision:
    """Validate and evaluate a reported experiment without upgrading its evidence."""
    if not isinstance(report, Mapping):
        raise ValueError("cada experimento debe ser un objeto/diccionario")

    experiment_id = report.get("experiment_id")
    domain = report.get("domain")
    if not isinstance(experiment_id, str) or not experiment_id.strip():
        raise ValueError("experiment_id debe ser texto no vacío")
    if not isinstance(domain, str) or not domain.strip():
        raise ValueError("domain debe ser texto no vacío")
    experiment_id = experiment_id.strip()
    domain = domain.strip().lower()

    baseline = _number(report.get("baseline_mae"), "baseline_mae", minimum=0, strict=True)
    model = _number(report.get("model_mae"), "model_mae", minimum=0)
    walkforward_raw = report.get("walkforward_mae")
    walkforward = None if walkforward_raw is None else _number(
        walkforward_raw, "walkforward_mae", minimum=0
    )

    test_n = report.get("test_n")
    if test_n is not None and (
        isinstance(test_n, bool) or not isinstance(test_n, int) or test_n <= 0
    ):
        raise ValueError("test_n debe ser un entero positivo")

    passed, total = _validate_configurations(report)
    hashes = _validate_hashes(report.get("source_hashes", []), "source_hashes")
    if len(hashes) != len(set(hashes)):
        raise ValueError("source_hashes no debe contener duplicados")
    notes = report.get("notes", [])
    if not isinstance(notes, list) or any(not isinstance(note, str) for note in notes):
        raise ValueError("notes debe ser una lista de textos")
    if report.get("source") is not None and not isinstance(report.get("source"), str):
        raise ValueError("source debe ser texto")
    if report.get("period") is not None and not isinstance(report.get("period"), (str, list, tuple, dict)):
        raise ValueError("period debe ser texto, lista, tupla u objeto")

    improvement = 100.0 * (baseline - model) / baseline
    wf_improvement = (
        100.0 * (baseline - walkforward) / baseline if walkforward is not None else None
    )
    wf_vs_model = (
        100.0 * (model - walkforward) / model
        if walkforward is not None and model > 0 else None
    )

    reproduction_complete = _reproduction_metadata_complete(report.get("reproduction"))
    if improvement <= 0:
        status = "NO_IMPROVEMENT"
        grade = "REPORTED_RESULT"
        point = "HOLD_AND_REVIEW"
        action = "Investigar el resultado; no avanzar a piloto."
    elif reproduction_complete:
        status = "IMPROVEMENT_REPORTED_REPRODUCTION_AUDIT_PENDING"
        grade = "REPRODUCTION_METADATA_COMPLETE_PENDING_AUDIT"
        point = "INDEPENDENT_REPRODUCTION_AUDIT"
        action = "Auditar protocolo, independencia del revisor y artefactos antes de cualquier piloto."
    else:
        status = "REPORTED_IMPROVEMENT_PENDING_REPRODUCTION"
        grade = "REPORTED_RESULT_NOT_INDEPENDENTLY_REPRODUCED"
        point = "REPRODUCE_ON_EXISTING_ARTIFACTS"
        action = "Reejecutar independientemente el pipeline sobre artefactos preservados."

    metrics = {
        "baseline_mae": baseline,
        "model_mae": model,
        "model_mae_improvement_pct": round(improvement, 6),
        "walkforward_mae": walkforward,
        "walkforward_vs_baseline_improvement_pct": (
            round(wf_improvement, 6) if wf_improvement is not None else None
        ),
        "walkforward_vs_model_mae_reduction_pct": (
            round(wf_vs_model, 6) if wf_vs_model is not None else None
        ),
        "test_n": test_n,
        "configurations_passed": passed,
        "configurations_total": total,
        "source_hashes_count": len(hashes),
    }
    limitations = [
        "El registro valida estructura y consistencia, no la veracidad de la fuente.",
        "Un SHA-256 identifica contenido; no demuestra su autenticidad ni corrección.",
        "Una mejora reportada no demuestra superioridad universal.",
        "La calidad predictiva no demuestra valor comercial ni rentabilidad financiera.",
        "Metadatos completos de reproducción no equivalen a auditoría independiente.",
        "Placebos, controles negativos y pruebas de leakage deben documentarse por experimento.",
        "Agentes o tríadas no se consideran activos sin logs de ejecución verificables.",
    ]
    payload = {
        "schema": SCHEMA_VERSION,
        "experiment_id": experiment_id,
        "domain": domain,
        "status": status,
        "point_albedrio": point,
        "metrics": metrics,
        "evidence_grade": grade,
        "next_action": action,
        "limitations": limitations,
        "source": report.get("source"),
        "period": report.get("period"),
        "source_hashes": hashes,
        "reproduction": report.get("reproduction"),
        "protocol": report.get("protocol"),
        "notes": notes,
    }
    return EvolutionDecision(
        experiment_id, domain, status, point, metrics, grade, action,
        limitations, sha256_json(payload)
    )


def build_cer_bundle(reports: list[Mapping[str, Any]], *,
                     code_version: str = "unknown",
                     environment: str = "unspecified") -> dict[str, Any]:
    """Build a content-addressed CER bundle; timestamp is outside its content hash."""
    if not isinstance(reports, list):
        raise ValueError("reports debe ser una lista")
    if not isinstance(code_version, str) or not code_version.strip():
        raise ValueError("code_version debe ser texto no vacío")
    if not isinstance(environment, str) or not environment.strip():
        raise ValueError("environment debe ser texto no vacío")
    decisions = [asdict(evaluate_experiment(item)) for item in reports]
    ids = [item["experiment_id"] for item in decisions]
    if len(ids) != len(set(ids)):
        raise ValueError("experiment_id duplicado dentro del bundle")
    content = {
        "schema": "CEUNIA-CER-BUNDLE-2.0",
        "code_version": code_version,
        "environment": environment,
        "experiment_count": len(decisions),
        "decisions": decisions,
        "evolution_policy": {
            "preserve_original_reports": True,
            "record_negative_results": True,
            "require_pre_registered_thresholds": True,
            "require_placebo_or_negative_control_when_applicable": True,
            "require_leakage_review_for_predictive_experiments": True,
            "meta_observation_before_irreversible_action": True,
            "finance_execution": "research_only_no_trading",
            "triads_state": "DESIGNED_NOT_ACTIVE_UNLESS_LOGGED",
        },
    }
    return {
        **content,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "bundle_sha256": sha256_json(content),
    }
