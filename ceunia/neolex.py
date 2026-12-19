"""NEOLEX Ω 0.2: auditable lexical-gap discovery and candidate registry.

The kernel detects gaps only against a supplied local lexicon. It does not
claim historical novelty, dictionary acceptance, semantic equivalence, or
causal generativity.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
import unicodedata
from typing import Iterable, Mapping, Sequence

SCHEMA_VERSION = "NEOLEX-OMEGA-0.2"
VALID_STATUSES = {
    "experimental",
    "documented_usage",
    "under_review",
    "accepted_external",
}
STATUS_EVIDENCE_FIELDS = {"source", "reviewer", "reviewed_at_utc", "reference"}
TOKEN_RE = re.compile(r"[^\wáéíóúüñ-]+", re.IGNORECASE)


def normalize_term(value: str) -> str:
    """Normalize a lexical form for exact local matching, not fuzzy semantics."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("term_must_be_non_empty_text")
    normalized = unicodedata.normalize("NFKC", value).casefold().strip()
    normalized = TOKEN_RE.sub(" ", normalized)
    return " ".join(normalized.split())


def _digest(payload: Mapping) -> str:
    encoded = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _utc_timestamp(value: str | None) -> str:
    if value is None:
        parsed = datetime.now(timezone.utc)
    else:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("created_at_utc_must_be_iso8601")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("created_at_utc_must_be_iso8601") from exc
        if parsed.tzinfo is None:
            raise ValueError("created_at_utc_must_include_timezone")
        parsed = parsed.astimezone(timezone.utc)
    return parsed.isoformat().replace("+00:00", "Z")


def _string_sequence(values: Iterable[str], field_name: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{field_name}_must_be_a_sequence_of_strings")
    try:
        result = tuple(values)
    except TypeError as exc:
        raise ValueError(f"{field_name}_must_be_iterable") from exc
    if any(not isinstance(value, str) or not value.strip() for value in result):
        raise ValueError(f"{field_name}_must_contain_non_empty_strings")
    return tuple(value.strip() for value in result)


def _status_evidence(value: Mapping[str, str] | None, status: str) -> tuple[tuple[str, str], ...] | None:
    if value is None:
        if status != "experimental":
            raise ValueError("non_experimental_status_requires_status_evidence")
        return None
    if not isinstance(value, Mapping):
        raise ValueError("status_evidence_must_be_a_mapping")
    if not STATUS_EVIDENCE_FIELDS.issubset(value):
        raise ValueError("status_evidence_missing_required_fields")
    evidence = {}
    for key in STATUS_EVIDENCE_FIELDS:
        item = value[key]
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"status_evidence_{key}_must_be_non_empty_text")
        evidence[key] = item.strip()
    evidence["reviewed_at_utc"] = _utc_timestamp(evidence["reviewed_at_utc"])
    return tuple(sorted(evidence.items()))


@dataclass(frozen=True)
class LexicalGap:
    phenomenon_id: str
    description: str
    observed_context: str
    existing_labels: tuple[str, ...]
    gap_status: str
    gap_hash: str


@dataclass(frozen=True)
class LexicalCandidate:
    candidate_id: str
    term: str
    normalized_term: str
    definition: str
    formation: str
    context: str
    related_terms: tuple[str, ...]
    possibilities: tuple[str, ...]
    novelty_status: str
    status: str
    status_evidence: tuple[tuple[str, str], ...] | None
    created_at_utc: str
    record_sha256: str


def detect_lexical_gaps(
    observations: Sequence[Mapping],
    known_terms: Iterable[str],
) -> list[LexicalGap]:
    """Flag observations lacking an exact label in the supplied local lexicon.

    This conservative baseline does not infer semantic equivalence and does
    not claim absence from Spanish or any external corpus.
    """
    if isinstance(observations, (str, bytes)) or not isinstance(observations, Sequence):
        raise ValueError("observations_must_be_a_sequence")
    known_values = _string_sequence(known_terms, "known_terms")
    known = {normalize_term(term) for term in known_values}
    gaps: list[LexicalGap] = []
    seen_ids: set[str] = set()
    for item in observations:
        if not isinstance(item, Mapping):
            raise ValueError("each_observation_must_be_a_mapping")
        phenomenon_id = item.get("phenomenon_id")
        description = item.get("description")
        context = item.get("context", "")
        labels = item.get("labels", ())
        if not isinstance(phenomenon_id, str) or not phenomenon_id.strip():
            raise ValueError("phenomenon_id_must_be_non_empty_text")
        if not isinstance(description, str) or not description.strip():
            raise ValueError("description_must_be_non_empty_text")
        if not isinstance(context, str):
            raise ValueError("context_must_be_text")
        if isinstance(labels, (str, bytes)) or not isinstance(labels, (list, tuple)):
            raise ValueError("labels_must_be_a_sequence_of_strings")
        label_values = _string_sequence(labels, "labels")
        phenomenon_id = phenomenon_id.strip()
        if phenomenon_id in seen_ids:
            raise ValueError("duplicate_phenomenon_id")
        seen_ids.add(phenomenon_id)
        matched = any(normalize_term(label) in known for label in label_values)
        status = "label_found_in_local_lexicon" if matched else "potential_local_lexical_gap"
        payload = {
            "schema_version": SCHEMA_VERSION,
            "phenomenon_id": phenomenon_id,
            "description": description.strip(),
            "observed_context": context.strip(),
            "existing_labels": list(label_values),
            "gap_status": status,
        }
        gaps.append(LexicalGap(
            phenomenon_id=phenomenon_id,
            description=description.strip(),
            observed_context=context.strip(),
            existing_labels=label_values,
            gap_status=status,
            gap_hash=_digest(payload),
        ))
    return gaps


def propose_candidate(
    *,
    term: str,
    definition: str,
    formation: str,
    context: str,
    known_terms: Iterable[str] = (),
    related_terms: Iterable[str] = (),
    possibilities: Iterable[str] = (),
    status: str = "experimental",
    status_evidence: Mapping[str, str] | None = None,
    created_at_utc: str | None = None,
) -> LexicalCandidate:
    """Create a traceable proposal without asserting dictionary acceptance."""
    normalized = normalize_term(term)
    for field_name, value in (
        ("definition", definition),
        ("formation", formation),
        ("context", context),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name}_must_be_non_empty_text")
    if not isinstance(status, str) or status not in VALID_STATUSES:
        raise ValueError("unsupported_candidate_status")

    related = _string_sequence(related_terms, "related_terms")
    enabled = _string_sequence(possibilities, "possibilities")
    evidence = _status_evidence(status_evidence, status)
    known_values = _string_sequence(known_terms, "known_terms")
    known = {normalize_term(value) for value in known_values}
    novelty = (
        "present_in_supplied_local_lexicon"
        if normalized in known
        else "not_found_in_supplied_local_lexicon"
    )
    created = _utc_timestamp(created_at_utc)

    identity = {
        "schema_version": SCHEMA_VERSION,
        "normalized_term": normalized,
        "definition": definition.strip(),
        "formation": formation.strip(),
        "context": context.strip(),
        "related_terms": list(related),
        "possibilities": list(enabled),
    }
    candidate_id = _digest(identity)[:20]
    record_payload = {
        **identity,
        "candidate_id": candidate_id,
        "term": term.strip(),
        "novelty_status": novelty,
        "status": status,
        "status_evidence": dict(evidence) if evidence is not None else None,
        "created_at_utc": created,
    }
    return LexicalCandidate(
        candidate_id=candidate_id,
        term=term.strip(),
        normalized_term=normalized,
        definition=definition.strip(),
        formation=formation.strip(),
        context=context.strip(),
        related_terms=related,
        possibilities=enabled,
        novelty_status=novelty,
        status=status,
        status_evidence=evidence,
        created_at_utc=created,
        record_sha256=_digest(record_payload),
    )


def candidate_to_dict(candidate: LexicalCandidate) -> dict:
    """Return a JSON-ready record with the complete record hash."""
    result = asdict(candidate)
    result["related_terms"] = list(candidate.related_terms)
    result["possibilities"] = list(candidate.possibilities)
    result["status_evidence"] = (
        dict(candidate.status_evidence)
        if candidate.status_evidence is not None
        else None
    )
    return result


def evaluate_generativity(candidate: LexicalCandidate) -> dict:
    """Return descriptive indicators, not a scientific validity score."""
    return {
        "candidate_id": candidate.candidate_id,
        "declared_possibility_count": len(candidate.possibilities),
        "has_context": bool(candidate.context),
        "has_formation_explanation": bool(candidate.formation),
        "novelty_status": candidate.novelty_status,
        "status": candidate.status,
        "interpretation": (
            "descriptive_proposal_only; corpus novelty, comprehension and "
            "causal generativity require separate studies"
        ),
    }
