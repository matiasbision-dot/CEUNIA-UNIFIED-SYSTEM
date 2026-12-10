"""Deterministic synthetic replay for continuous NEOGENESIS + Punto Albedrío.

This validates event capture, evidence preservation, checkpoint linkage and
reproducibility. It does not estimate real-world efficacy or consciousness.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceunia.neogenesis_runtime import (  # noqa: E402
    EvidenceLevel,
    EvolutionDecision,
    NeogenesisRuntime,
)


def build_replay() -> dict:
    runtime = NeogenesisRuntime()
    cases = [
        {
            "id": "case-positive",
            "observation": "A candidate improvement passed its predeclared validation check.",
            "level": EvidenceLevel.VERIFIED,
            "decision": EvolutionDecision.CONTINUE,
            "rationale": "The specified validation evidence is positive; continue to the next gated stage.",
            "refs": ("fixture:positive-01",),
        },
        {
            "id": "case-negative",
            "observation": "The candidate regressed on the holdout evaluation.",
            "level": EvidenceLevel.NEGATIVE,
            "decision": EvolutionDecision.STOP,
            "rationale": "Preserve the negative result and stop this candidate pending redesign.",
            "refs": ("fixture:negative-01",),
        },
        {
            "id": "case-uncertain",
            "observation": "The signal is provisional and the independent replication is pending.",
            "level": EvidenceLevel.PROVISIONAL,
            "decision": EvolutionDecision.WAIT,
            "rationale": "Do not promote a provisional signal; wait for independent replication.",
            "refs": ("fixture:uncertain-01",),
        },
        {
            "id": "case-transform",
            "observation": "The current approach misses a predeclared constraint, but a bounded alternative exists.",
            "level": EvidenceLevel.VERIFIED,
            "decision": EvolutionDecision.TRANSFORM,
            "rationale": "Transform the candidate because the current design violates the stated constraint.",
            "refs": ("fixture:constraint-01",),
        },
    ]

    for index, case in enumerate(cases, start=1):
        runtime.observe(
            event_id=f"{case['id']}-observation",
            occurred_at=f"2026-12-10T12:{index:02d}:00Z",
            content=case["observation"],
            evidence_level=case["level"],
            evidence_refs=case["refs"],
        )
        runtime.punto_albedrio(
            event_id=f"{case['id']}-pa",
            occurred_at=f"2026-12-10T12:{index:02d}:30Z",
            decision=case["decision"],
            rationale=case["rationale"],
            evidence_refs=case["refs"],
        )
        runtime.record_action_result(
            event_id=f"{case['id']}-outcome",
            occurred_at=f"2026-12-10T12:{index:02d}:45Z",
            content="Synthetic replay recorded; no external action was executed.",
            evidence_level=EvidenceLevel.UNKNOWN,
            evidence_refs=(f"fixture:outcome-{index:02d}",),
        )

    events = runtime.events
    pa_events = [event for event in events if event.kind == "punto_albedrio"]
    negative_events = [event for event in events if event.evidence_level == "negative"]
    decisions = {}
    for event in pa_events:
        decision = json.loads(event.content)["decision"]
        decisions[decision] = decisions.get(decision, 0) + 1

    report = {
        "benchmark": "neogenesis-pa-deterministic-replay-v1",
        "scope": "synthetic_software_behavior_only",
        "event_count": len(events),
        "punto_albedrio_checkpoints": len(pa_events),
        "decision_distribution": dict(sorted(decisions.items())),
        "hash_chain_valid": runtime.verify_chain(),
        "all_checkpoints_reference_prior_state": all(
            event.basis_hash == event.previous_hash and event.previous_hash != "0" * 64
            for event in pa_events
        ),
        "negative_evidence_preserved": len(negative_events) == 1,
        "jsonl_sha256": hashlib.sha256(runtime.export_jsonl().encode("utf-8")).hexdigest(),
        "limitations": [
            "Synthetic fixtures only; no human or live-system outcomes.",
            "Does not compare decision quality against a conventional development process.",
            "Does not establish causal improvement, consciousness, or autonomous agency.",
            "Hash chaining detects record alteration but does not authenticate evidence truth.",
        ],
    }
    report["checks_passed"] = all(
        report[key]
        for key in (
            "hash_chain_valid",
            "all_checkpoints_reference_prior_state",
            "negative_evidence_preserved",
        )
    )
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    report["report_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return report


if __name__ == "__main__":
    output = Path("/tmp/neogenesis_pa_replay_report.json")
    result = build_replay()
    output.write_text(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
    if not result["checks_passed"]:
        raise SystemExit(1)
