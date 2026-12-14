"""Build a reproducible NEOGÉNESIS JSONL log from retained GitHub CI artifacts."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

# Running a file under scripts/ puts that directory, not the repository root, on sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ceunia.artifact_import import import_ci_reports, import_neogenesis_replay_report
from ceunia.neogenesis_runtime import NeogenesisRuntime


def _load_report(path: Path) -> dict:
    if path.is_dir():
        candidates = sorted(path.glob("*.json"))
        if len(candidates) != 1:
            raise ValueError(f"{path}: expected exactly one JSON report, found {len(candidates)}")
        path = candidates[0]
    if not path.is_file():
        raise FileNotFoundError(path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path}: report root must be a JSON object")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pacr", type=Path, required=True)
    parser.add_argument("--potercia-original", type=Path, required=True)
    parser.add_argument("--potercia-replication", type=Path, required=True)
    parser.add_argument("--meta-learning", type=Path, required=True)
    parser.add_argument("--neogenesis-replay", type=Path, required=True)
    parser.add_argument("--observed-at", default=None,
                        help="Timezone-aware ISO-8601 timestamp; defaults to current UTC.")
    parser.add_argument("--output", type=Path, required=True,
                        help="New JSONL output path. Existing files are never overwritten.")
    parser.add_argument("--manifest", type=Path, required=True,
                        help="New JSON manifest path. Existing files are never overwritten.")
    args = parser.parse_args(argv)

    occurred_at = args.observed_at or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    # Validate the timestamp before any output is created.
    from ceunia.neogenesis_runtime import _parse_timestamp
    _parse_timestamp(occurred_at)

    if args.output.exists() or args.manifest.exists():
        raise FileExistsError("refusing to overwrite an existing event log or manifest")

    pacr = _load_report(args.pacr)
    potercia_original = _load_report(args.potercia_original)
    potercia_replication = _load_report(args.potercia_replication)
    meta_learning = _load_report(args.meta_learning)
    replay = _load_report(args.neogenesis_replay)

    artifact_refs = (
        "github_actions_run:46594842855/artifact:ceunia-e-pacr-v04-synthetic-report",
        "github_actions_run:48434381161/artifact:ceunia-potercia-v2-report",
        "github_actions_run:48453126846/artifact:ceunia-potercia-v2-independent-replication-seeds-32-63",
        "github_actions_run:49120823475/artifact:ceunia-meta-learning-synthetic-report",
        "github_actions_run:48595860995/artifact:neogenesis-punto-albedrio-replay-report",
    )

    runtime = NeogenesisRuntime()
    summary = import_ci_reports(
        runtime, pacr_report=pacr,
        potercia_reports=(potercia_original, potercia_replication),
        meta_learning_report=meta_learning,
        occurred_at=occurred_at,
        event_prefix="ci-learning-continuum-2026-12",
        source_artifact_refs_by_module={
            "pacr_v04": (artifact_refs[0],),
            "potercia_v2": (artifact_refs[1], artifact_refs[2]),
            "meta_learning_exp001": (artifact_refs[3],),
        },
    )
    replay_added = import_neogenesis_replay_report(
        runtime, replay, occurred_at=occurred_at,
        event_prefix="ci-neogenesis-pa-replay",
        source_artifact_refs=(artifact_refs[-1],),
    )
    if not runtime.verify_chain():
        raise RuntimeError("NEOGENESIS event chain verification failed")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        handle.write(runtime.export_jsonl() + "\n")
    manifest = {
        "schema": "CEUNIA-LEARNING-CONTINUUM-IMPORT-1.0",
        "observed_at": occurred_at,
        "source_artifact_refs": list(artifact_refs),
        "source_artifact_refs_by_family": {
            "pacr_v04": [artifact_refs[0]],
            "potercia_v2": [artifact_refs[1], artifact_refs[2]],
            "meta_learning_exp001": [artifact_refs[3]],
            "neogenesis_replay": [artifact_refs[4]],
        },
        "summary": asdict(summary),
        "neogenesis_replay_observation_imported": replay_added,
        "total_events": len(runtime.events),
        "event_head_before_replay": summary.event_head,
        "final_event_head": runtime.head_hash,
        "event_chain_valid": runtime.verify_chain(),
        "scope": "synthetic_research_and_replay_integrity_only",
        "limitations": [
            "No real-world efficacy or external transfer is established.",
            "No human benefit, consciousness, or autonomous agency is established.",
            "No action execution, model modification, or production promotion occurs.",
            "Inferential intervals remain in source reports and are not recomputed.",
        ],
    }
    with args.manifest.open("x", encoding="utf-8") as handle:
        json.dump(manifest, handle, sort_keys=True, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(json.dumps({
        "total_events": len(runtime.events),
        "observations": summary.observations_imported + int(replay_added),
        "evaluations": summary.evaluations_imported,
        "punto_albedrio_checkpoints": summary.pa_checkpoints_imported,
        "assessments": summary.assessments,
        "event_chain_valid": runtime.verify_chain(),
        "output": str(args.output),
        "manifest": str(args.manifest),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"artifact import failed: {exc}", file=sys.stderr)
        raise
