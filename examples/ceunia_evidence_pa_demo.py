"""End-to-end synthetic demonstration of evidence -> assessment -> PA -> ledger.

This is a deterministic software-behavior demonstration, not a scientific benchmark.
All inputs are synthetic fixtures; no external action is executed.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ceunia.learning_continuum import (
    AssessmentStatus, EvidenceRecord, LearningContinuum, MetricDirection,
)
from ceunia.neogenesis_runtime import (
    GENESIS_HASH, EvidenceLevel, EvolutionDecision, NeogenesisRuntime,
)

OBSERVED_AT = "2026-12-14T00:00:00Z"
ARTIFACT_DIR = Path("artifacts/ceunia-evidence-pa-demo")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_exported_jsonl(jsonl: str) -> bool:
    """Verify exported event bytes independently of the in-memory runtime."""
    previous = GENESIS_HASH
    seen: set[str] = set()
    try:
        for line in jsonl.splitlines():
            if not line:
                continue
            event = json.loads(line)
            event_id = event["event_id"]
            if not isinstance(event_id, str) or not event_id or event_id in seen:
                return False
            if event["previous_hash"] != previous or event["basis_hash"] != previous:
                return False
            digest = event["digest"]
            fields = {key: value for key, value in event.items() if key != "digest"}
            canonical = json.dumps(
                fields, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                allow_nan=False,
            ).encode("utf-8")
            if _sha256(canonical) != digest:
                return False
            previous = digest
            seen.add(event_id)
    except (KeyError, TypeError, ValueError, json.JSONDecodeError):
        return False
    return True


def _record(record_id: str, module: str, value: float, fixture_hash: str,
            level: EvidenceLevel = EvidenceLevel.VERIFIED) -> EvidenceRecord:
    return EvidenceRecord(
        record_id=record_id,
        module=module,
        domain="demo_domain",
        task_family="demo_task",
        protocol="CEUNIA-EVIDENCE-PA-DEMO-1.1",
        comparison_group="fixture-cohort-001",
        metric="loss",
        value=value,
        unit="arbitrary_loss",
        direction=MetricDirection.LOWER,
        sample_size=4,
        evidence_level=level,
        scope="synthetic",
        observed_at=OBSERVED_AT,
        evidence_refs=(f"demo_fixture_sha256:{fixture_hash}",),
        limitations=("Deterministic software fixture; not real-world efficacy evidence.",),
    )


def run_demo() -> dict:
    fixture = {
        "description": "Three deliberately distinct synthetic outcomes.",
        "cases": [
            {"id": "favorable", "baseline": 0.50, "candidate": 0.40, "level": "verified"},
            {"id": "neutral", "baseline": 0.50, "candidate": 0.50, "level": "verified"},
            {"id": "negative", "baseline": 0.50, "candidate": 0.45, "level": "negative"},
        ],
    }
    fixture_bytes = json.dumps(
        fixture, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    fixture_hash = _sha256(fixture_bytes)

    runtime = NeogenesisRuntime()
    continuum = LearningContinuum(runtime)
    statuses = {}
    for case in fixture["cases"]:
        baseline = _record(
            f"{case['id']}-baseline", "demo:baseline",
            case["baseline"], fixture_hash,
        )
        candidate = _record(
            f"{case['id']}-candidate", "demo:candidate",
            case["candidate"], fixture_hash, EvidenceLevel(case["level"]),
        )
        assessment = continuum.evaluate(
            baseline=baseline,
            candidate=candidate,
            event_prefix=f"demo-{case['id']}",
            occurred_at=OBSERVED_AT,
            pa_decision=EvolutionDecision.WAIT,
            rationale=(
                "Fixture-only demonstration. Preserve the assessment; wait for "
                "original artifacts and independent validation. No execution or promotion."
            ),
        )
        statuses[case["id"]] = {
            "status": assessment.status.value,
            "delta": assessment.delta,
            "favorable": assessment.favorable,
            "promotion_authorized": assessment.promotion_authorized,
            "reasons": list(assessment.reasons),
        }

    jsonl = runtime.export_jsonl()
    events = [json.loads(line) for line in jsonl.splitlines() if line]
    pa_events = [event for event in events if event["kind"] == "punto_albedrio"]
    decisions = [json.loads(event["content"])["decision"] for event in pa_events]
    payload = {
        "demo": "CEUNIA-EVIDENCE-PA-END-TO-END-1.1",
        "scope": "synthetic_software_behavior_only",
        "fixture_sha256": fixture_hash,
        "cases": statuses,
        "event_count": len(events),
        "event_kinds": [event["kind"] for event in events],
        "pa_decisions": decisions,
        "hash_chain_valid": runtime.verify_chain(),
        "exported_jsonl_valid": verify_exported_jsonl(jsonl),
        "jsonl_sha256": _sha256(jsonl.encode("utf-8")),
        "final_event_head": runtime.head_hash,
        "negative_evidence_preserved": (
            statuses["negative"]["status"] == AssessmentStatus.NEGATIVE_RESULT.value
        ),
        "no_action_executed": not any(event["kind"] == "action_result" for event in events),
        "promotion_authorized": any(
            case["promotion_authorized"] for case in statuses.values()
        ),
        "limitations": [
            "Inputs are deterministic fixtures, not recovered historical source artifacts.",
            "No statistical inference or real-world transfer is tested.",
            "Punto Albedrio is consultative and records WAIT; it executes nothing.",
        ],
        "event_log_jsonl": jsonl,
    }
    payload["report_sha256"] = _sha256(json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8"))
    return payload


def write_artifacts(report: dict, artifact_dir: Path = ARTIFACT_DIR) -> dict:
    """Persist inspectable report, event log and manifest for CI upload."""
    artifact_root = Path(artifact_dir)
    artifact_root.mkdir(parents=True, exist_ok=True)
    report_bytes = json.dumps(
        report, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False,
    ).encode("utf-8") + b"\n"
    jsonl_bytes = report["event_log_jsonl"].encode("utf-8")
    manifest = {
        "schema": "ceunia.evidence_pa_demo.manifest.v1",
        "demo": report["demo"],
        "scope": report["scope"],
        "fixture_sha256": report["fixture_sha256"],
        "report_sha256": report["report_sha256"],
        "report_file_sha256": _sha256(report_bytes),
        "jsonl_sha256": _sha256(jsonl_bytes),
        "final_event_head": report["final_event_head"],
        "event_count": report["event_count"],
        "hash_chain_valid": report["hash_chain_valid"],
        "exported_jsonl_valid": report["exported_jsonl_valid"],
    }
    manifest_bytes = json.dumps(
        manifest, indent=2, sort_keys=True, ensure_ascii=False,
    ).encode("utf-8") + b"\n"
    (artifact_root / "report.json").write_bytes(report_bytes)
    (artifact_root / "events.jsonl").write_bytes(jsonl_bytes)
    (artifact_root / "manifest.json").write_bytes(manifest_bytes)
    return manifest


def main() -> None:
    report = run_demo()
    manifest = write_artifacts(report)
    printable = {key: value for key, value in report.items() if key != "event_log_jsonl"}
    printable["artifact_manifest"] = manifest
    print(json.dumps(printable, indent=2, sort_keys=True, ensure_ascii=False))
    if not report["hash_chain_valid"] or not report["exported_jsonl_valid"]:
        raise SystemExit("CEUNIA evidence/PA demo integrity check failed")
    if not report["negative_evidence_preserved"]:
        raise SystemExit("CEUNIA negative evidence preservation failed")
    if report["promotion_authorized"] or not report["no_action_executed"]:
        raise SystemExit("CEUNIA evidence/PA safety boundary failed")


if __name__ == "__main__":
    main()
