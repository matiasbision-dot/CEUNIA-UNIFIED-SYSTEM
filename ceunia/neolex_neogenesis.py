"""Bridge NEOLEX Ω candidates into the shared Neogenesis event runtime.

Lexical proposals become hypotheses only. This adapter never promotes a term,
changes the approved lexicon, grants permissions, or executes actions.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json

from .neolex import LexicalCandidate, candidate_to_dict
from .neogenesis_runtime import EvolutionEvent, NeogenesisRuntime


@dataclass(frozen=True)
class LexicalIngestionResult:
    event: EvolutionEvent
    already_recorded: bool


def record_lexical_candidate(
    runtime: NeogenesisRuntime,
    candidate: LexicalCandidate,
    *,
    occurred_at_utc: str | None = None,
    source_reference: str | None = None,
    declared_author: str | None = None,
) -> LexicalIngestionResult:
    """Append a lexical candidate as an UNKNOWN-evidence hypothesis.

    Candidate identity and full-record digest are both preserved. Replaying the
    same candidate is idempotent; a changed record digest creates a new event.
    Author and source are optional declarations, never inferred by this bridge.
    """
    if not isinstance(runtime, NeogenesisRuntime):
        raise ValueError("runtime_must_be_NeogenesisRuntime")
    if not isinstance(candidate, LexicalCandidate):
        raise ValueError("candidate_must_be_LexicalCandidate")
    for field, value in (
        ("source_reference", source_reference),
        ("declared_author", declared_author),
    ):
        if value is not None and (
            not isinstance(value, str) or not value.strip() or value != value.strip()
        ):
            raise ValueError(f"{field}_must_be_nonempty_trimmed_text_or_none")

    if occurred_at_utc is None:
        occurred_at_utc = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    if not isinstance(occurred_at_utc, str) or not occurred_at_utc.strip():
        raise ValueError("occurred_at_utc_must_be_iso8601")
    try:
        stamp = datetime.fromisoformat(occurred_at_utc.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("occurred_at_utc_must_be_iso8601") from exc
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError("occurred_at_utc_must_include_timezone")

    candidate_payload = candidate_to_dict(candidate)
    event_id = f"neolex:{candidate.candidate_id}:{candidate.record_sha256}"
    payload = {
        "schema": "CEUNIA_NEOLEX_NEOGENESIS_BRIDGE_V1",
        "component": "neolex_neogenesis_bridge",
        "candidate": candidate_payload,
        "source_reference": source_reference,
        "declared_author": declared_author,
        "adoption_status": "not_adopted",
        "authorization_status": "not_granted",
        "execution_status": "not_executed",
    }
    content = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )

    for existing in runtime.events:
        if existing.event_id == event_id:
            if existing.content != content or existing.kind != "hypothesis":
                raise ValueError("existing_neolex_event_conflicts_with_candidate")
            return LexicalIngestionResult(event=existing, already_recorded=True)

    refs = [f"sha256:neolex-record:{candidate.record_sha256}"]
    if source_reference is not None:
        refs.append(source_reference)
    event = runtime.hypothesize(
        event_id=event_id,
        occurred_at=stamp.isoformat().replace("+00:00", "Z"),
        content=content,
        evidence_refs=tuple(refs),
    )
    return LexicalIngestionResult(event=event, already_recorded=False)
