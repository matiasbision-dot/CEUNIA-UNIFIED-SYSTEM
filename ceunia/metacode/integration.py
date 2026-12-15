"""Local integration between MetaCode CER bundles and the CEUNIA runtime.
The CER bundle remains the content-addressed evidence artifact. Runtime health
and metrics are a separate operational snapshot, never scientific validation.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
import tempfile
from typing import Any, Mapping
from ceunia.metacode.evolution import build_cer_bundle, sha256_json

def consolidate_evidence(
    reports: list[Mapping[str, Any]],
    output_dir: str | os.PathLike[str],
    *,
    code_version: str = "unknown",
    environment: str = "unspecified",
    runtime: Any | None = None,
) -> dict[str, Any]:
    """Build and persist a deterministic CER bundle with optional runtime status."""
    bundle = build_cer_bundle(reports, code_version=code_version, environment=environment)
    folder = Path(output_dir).expanduser()
    folder.mkdir(parents=True, exist_ok=True)
    artifact = folder / (bundle["bundle_sha256"] + ".cer.json")
    encoded = json.dumps(bundle, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False, allow_nan=False) + "\n"
    if artifact.exists():
        existing = json.loads(artifact.read_text(encoding="utf-8"))
        if existing.get("bundle_sha256") != bundle["bundle_sha256"]:
            raise ValueError("existing_CER_artifact_hash_mismatch")
        content = {k: v for k, v in existing.items()
                   if k not in {"created_at_utc", "bundle_sha256"}}
        if sha256_json(content) != existing["bundle_sha256"]:
            raise ValueError("existing_CER_artifact_integrity_failure")
        bundle = existing
    else:
        fd, temp_name = tempfile.mkstemp(prefix=".ceunia-cer-", suffix=".tmp",
                                         dir=str(folder))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(encoded)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, artifact)
        except Exception:
            try:
                os.unlink(temp_name)
            except FileNotFoundError:
                pass
            raise
    runtime_snapshot = None
    if runtime is not None:
        if not callable(getattr(runtime, "health", None)) or not callable(
            getattr(runtime, "metrics", None)
        ):
            raise TypeError("runtime_must_expose_health_and_metrics")
        runtime_snapshot = {
            "health": runtime.health(),
            "metrics": runtime.metrics(),
            "scope": "operational_snapshot_not_scientific_validation",
        }
    return {
        "artifact_path": str(artifact),
        "bundle_sha256": bundle["bundle_sha256"],
        "experiment_count": bundle["experiment_count"],
        "evidence_grades": sorted({d["evidence_grade"] for d in bundle["decisions"]}),
        "runtime_snapshot": runtime_snapshot,
        "evidence_status": "STRUCTURE_VALIDATED_SOURCE_TRUTH_NOT_ESTABLISHED",
    }
