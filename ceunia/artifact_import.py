"""Import validated CI artifacts into the append-only NEOGÉNESIS evidence log.

This module records source observations and paired assessments. It never executes
actions or promotes synthetic evidence to production.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Iterable

from .evidence_adapters import (
    adapt_meta_learning_exp001,
    adapt_pacr_v04,
    adapt_potercia_v2_reports,
)
from .learning_continuum import EvidenceRecord, assess_pair
from .neogenesis_runtime import (
    EvidenceLevel, EvolutionDecision, NeogenesisRuntime,
)


@dataclass(frozen=True)
class ImportSummary:
    observations_imported: int
    observations_skipped: int
    evaluations_imported: int
    pa_checkpoints_imported: int
    records: int
    assessments: int
    event_head: str


def _canonical_hash(payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=True, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _append_once(runtime: NeogenesisRuntime, *, event_id: str, occurred_at: str,
                 kind: str, content: str, evidence_level: EvidenceLevel,
                 evidence_refs: Iterable[str]) -> bool:
    """Append once; exact replays are skipped, conflicting replays are rejected."""
    refs = tuple(evidence_refs)
    for prior in runtime.events:
        if prior.event_id != event_id:
            continue
        from .neogenesis_runtime import _timestamp
        same = (
            prior.occurred_at == _timestamp(occurred_at)
            and prior.kind == kind
            and prior.content == content
            and prior.evidence_level == evidence_level.value
            and prior.evidence_refs == refs
        )
        if same:
            return False
        raise ValueError(f"artifact_import_event_id_collision:{event_id}")
    runtime.record(
        event_id=event_id, occurred_at=occurred_at, kind=kind,
        content=content, evidence_level=evidence_level,
        evidence_refs=refs,
    )
    return True


def _event_id(prefix: str, identity: str, suffix: str) -> str:
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:20]
    return f"{prefix}-{digest}-{suffix}"


def _record_payload(record: EvidenceRecord, source_refs: tuple[str, ...]) -> dict:
    return {
        "record_id": record.record_id,
        "module": record.module,
        "domain": record.domain,
        "task_family": record.task_family,
        "protocol": record.protocol,
        "comparison_group": record.comparison_group,
        "metric": record.metric,
        "value": float(record.value),
        "unit": record.unit,
        "direction": getattr(record.direction, "value", record.direction),
        "sample_size": record.sample_size,
        "evidence_level": getattr(record.evidence_level, "value", record.evidence_level),
        "scope": record.scope,
        "observed_at": record.observed_at,
        "artifact_sha256": record.artifact_sha256,
        "evidence_refs": list(record.evidence_refs),
        "source_artifact_refs": list(source_refs),
        "limitations": list(record.limitations),
    }


def _baseline_key(module: str) -> bool:
    return (
        module.endswith(":single_online_logistic")
        or module.endswith(":Core")
        or module.endswith(":fixed")
    )


def import_evidence_records(
    runtime: NeogenesisRuntime,
    records: Iterable[EvidenceRecord],
    *,
    occurred_at: str,
    event_prefix: str,
    source_artifact_refs: Iterable[str] = (),
    source_artifact_refs_by_module: dict[str, Iterable[str]] | None = None,
) -> ImportSummary:
    """Record observations, compare only within matching cohorts, and consult PA.

    Synthetic evidence always receives a WAIT checkpoint. A favorable synthetic
    metric is retained as a research observation, never promoted as real-world gain.
    """
    rows = tuple(records)
    if not rows:
        raise ValueError("no_evidence_records_to_import")
    if not event_prefix or event_prefix.strip() != event_prefix:
        raise ValueError("event_prefix_required")
    source_refs = tuple(source_artifact_refs)
    if any(not isinstance(ref, str) or not ref.strip() for ref in source_refs):
        raise ValueError("invalid_source_artifact_reference")
    scoped_refs = {}
    for prefix, refs in (source_artifact_refs_by_module or {}).items():
        if not isinstance(prefix, str) or not prefix.strip():
            raise ValueError("invalid_source_artifact_module_prefix")
        normalized = tuple(refs)
        if any(not isinstance(ref, str) or not ref.strip() for ref in normalized):
            raise ValueError("invalid_scoped_source_artifact_reference")
        scoped_refs[prefix] = normalized

    def refs_for(record: EvidenceRecord) -> tuple[str, ...]:
        matched = [ref for prefix, refs in scoped_refs.items()
                   if record.module == prefix or record.module.startswith(prefix + ":")
                   for ref in refs]
        return tuple(dict.fromkeys(source_refs + tuple(matched)))

    obs_added = obs_skipped = 0
    for record in rows:
        record_source_refs = refs_for(record)
        payload = _record_payload(record, record_source_refs)
        content = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=False, allow_nan=False)
        identity = record.record_id
        added = _append_once(
            runtime, event_id=_event_id(event_prefix, identity, "observation"),
            occurred_at=occurred_at, kind="observation", content=content,
            evidence_level=EvidenceLevel(record.evidence_level),
            evidence_refs=tuple(record.evidence_refs) + record_source_refs,
        )
        if added:
            obs_added += 1
        else:
            obs_skipped += 1

    # The comparability key deliberately includes domain, task, protocol, cohort,
    # metric, unit and direction. Cross-domain or cross-cohort scores never meet.
    groups: dict[tuple, list[EvidenceRecord]] = {}
    for record in rows:
        key = (
            record.domain, record.task_family, record.protocol,
            record.comparison_group, record.metric, record.unit,
            getattr(record.direction, "value", record.direction), record.scope,
        )
        groups.setdefault(key, []).append(record)

    evaluations = pa_added = assessment_count = 0
    for key, members in sorted(groups.items(), key=lambda item: repr(item[0])):
        baselines = [r for r in members if _baseline_key(r.module)]
        for baseline in baselines:
            candidates = [
                r for r in members
                if not _baseline_key(r.module)
                and not (baseline.module.endswith(":Core") and r.module.endswith(":Baseline"))
            ]
            for candidate in candidates:
                assessment = assess_pair(baseline, candidate)
                assessment_count += 1
                refs = tuple(dict.fromkeys(
                    baseline.evidence_refs + candidate.evidence_refs
                    + refs_for(baseline) + refs_for(candidate)
                ))
                payload = {
                    "status": assessment.status.value,
                    "baseline_record": baseline.record_id,
                    "candidate_record": candidate.record_id,
                    "comparison_key": list(key),
                    "delta": assessment.delta,
                    "favorable": assessment.favorable,
                    "promotion_authorized": False,
                    "reasons": list(assessment.reasons),
                    "inferential_statistics_recomputed": False,
                }
                evaluation_content = json.dumps(
                    payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
                )
                pair_id = f"{baseline.record_id}|{candidate.record_id}"
                added = _append_once(
                    runtime, event_id=_event_id(event_prefix, pair_id, "evaluation"),
                    occurred_at=occurred_at, kind="evaluation",
                    content=evaluation_content,
                    evidence_level=EvidenceLevel.VERIFIED,
                    evidence_refs=refs,
                )
                if added:
                    evaluations += 1

                # PA is consultative. Synthetic-only evidence defaults to WAIT.
                # No action_result event is created and no promotion is authorized.
                rationale = (
                    f"{assessment.status.value}; scope={candidate.scope}; "
                    "retain as research evidence and wait for independent transfer "
                    "or non-synthetic validation. No execution or promotion."
                )
                pa_content = json.dumps(
                    {"decision": EvolutionDecision.WAIT.value,
                     "rationale": rationale},
                    sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                )
                added = _append_once(
                    runtime, event_id=_event_id(event_prefix, pair_id, "pa"),
                    occurred_at=occurred_at, kind="punto_albedrio",
                    content=pa_content, evidence_level=EvidenceLevel.UNKNOWN,
                    evidence_refs=refs,
                )
                if added:
                    pa_added += 1

    return ImportSummary(
        observations_imported=obs_added,
        observations_skipped=obs_skipped,
        evaluations_imported=evaluations,
        pa_checkpoints_imported=pa_added,
        records=len(rows), assessments=assessment_count,
        event_head=runtime.head_hash,
    )


def import_ci_reports(
    runtime: NeogenesisRuntime,
    *,
    pacr_report: dict,
    potercia_reports: Iterable[dict],
    meta_learning_report: dict,
    occurred_at: str,
    event_prefix: str = "learning-continuum",
    source_artifact_refs: Iterable[str] = (),
    source_artifact_refs_by_module: dict[str, Iterable[str]] | None = None,
) -> ImportSummary:
    """Validate all three report families, then append them as one import batch."""
    records = (
        adapt_pacr_v04(pacr_report, observed_at=occurred_at)
        + adapt_potercia_v2_reports(potercia_reports, observed_at=occurred_at)
        + adapt_meta_learning_exp001(meta_learning_report, observed_at=occurred_at)
    )
    return import_evidence_records(
        runtime, records, occurred_at=occurred_at,
        event_prefix=event_prefix, source_artifact_refs=source_artifact_refs,
        source_artifact_refs_by_module=source_artifact_refs_by_module,
    )


def import_neogenesis_replay_report(
    runtime: NeogenesisRuntime,
    report: dict,
    *,
    occurred_at: str,
    event_prefix: str = "neogenesis-replay",
    source_artifact_refs: Iterable[str] = (),
) -> bool:
    """Record replay integrity separately from scientific or human efficacy."""
    if not isinstance(report, dict):
        raise ValueError("replay_report_must_be_object")
    expected = report.get("report_sha256")
    payload = dict(report)
    payload.pop("report_sha256", None)
    if not isinstance(expected, str) or _canonical_hash(payload) != expected:
        raise ValueError("neogenesis_replay_report_digest_mismatch")
    if report.get("benchmark") != "neogenesis-pa-deterministic-replay-v1":
        raise ValueError("unsupported_neogenesis_replay_benchmark")
    if report.get("hash_chain_valid") is not True or report.get("checks_passed") is not True:
        raise ValueError("neogenesis_replay_integrity_not_verified")
    refs = tuple(source_artifact_refs) + (
        f"report_sha256:{expected}",
        f"jsonl_sha256:{report.get('jsonl_sha256')}",
    )
    content = json.dumps({
        "benchmark": report["benchmark"],
        "event_count": report["event_count"],
        "punto_albedrio_checkpoints": report["punto_albedrio_checkpoints"],
        "decision_distribution": report["decision_distribution"],
        "negative_evidence_preserved": report["negative_evidence_preserved"],
        "hash_chain_valid": report["hash_chain_valid"],
        "scope": report["scope"],
        "limitations": report["limitations"],
        "claim_boundary": "replay_integrity_only_not_human_benefit_or_autonomous_agency",
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return _append_once(
        runtime, event_id=_event_id(event_prefix, expected, "observation"),
        occurred_at=occurred_at, kind="observation", content=content,
        evidence_level=EvidenceLevel.VERIFIED, evidence_refs=refs,
    )
