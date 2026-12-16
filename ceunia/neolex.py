"""NEOLEX Ω: auditable lexical-gap discovery and neologism proposal kernel.

The kernel does not claim that a term is historically new. It distinguishes
absence from a local lexicon from verified lexical novelty, and records
proposals as experimental until external corpus research and real usage exist.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
import unicodedata
from typing import Iterable, Mapping, Sequence

SCHEMA_VERSION = "NEOLEX-OMEGA-0.1"
VALID_STATUSES = {"experimental", "documented_usage", "under_review", "accepted"}
TOKEN_RE = re.compile(r"[^\wáéíóúüñ-]+", re.IGNORECASE)


def normalize_term(value: str) -> str:
    """Normalize a lexical form for exact local matching, not fuzzy semantics."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("term_must_be_non_empty_text")
    normalized = unicodedata.normalize("NFKC", value).casefold().strip()
    normalized = TOKEN_RE.sub(" ", normalized)
    return " ".join(normalized.split())


def _digest(payload: Mapping) -> str:
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                         separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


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
    created_at_utc: str
    record_sha256: str


def detect_lexical_gaps(
    observations: Sequence[Mapping],
    known_terms: Iterable[str],
) -> list[LexicalGap]:
    """Flag observations lacking an exact label in the supplied local lexicon.

    This is a conservative exact-match baseline. It does not infer semantic
    equivalence and does not claim absence from Spanish or other corpora.
    """
    known = {normalize_term(term) for term in known_terms}
    gaps: list[LexicalGap] = []
    seen_ids: set[str] = set()
    for item in observations:
        if not isinstance(item, Mapping):
            raise ValueError("each_observation_must_be_a_mapping")
        phenomenon_id = str(item.get("phenomenon_id", "")).strip()
        description = str(item.get("description", "")).strip()
        context = str(item.get("context", "")).strip()
        labels = item.get("labels", ())
        if not phenomenon_id or not description:
            raise ValueError("phenomenon_id_and_description_required")
        if phenomenon_id in seen_ids:
            raise ValueError("duplicate_phenomenon_id")
        seen_ids.add(phenomenon_id)
        if isinstance(labels, str) or not isinstance(labels, (list, tuple)):
            raise ValueError("labels_must_be_a_sequence_of_strings")
        if any(not isinstance(label, str) or not label.strip() for label in labels):
            raise ValueError("labels_must_contain_non_empty_strings")
        matched = any(normalize_term(label) in known for label in labels)
        status = "label_found_in_local_lexicon" if matched else "potential_local_lexical_gap"
        payload = {
            "phenomenon_id": phenomenon_id,
            "description": description,
            "observed_context": context,
            "existing_labels": list(labels),
            "gap_status": status,
        }
        gaps.append(LexicalGap(
            phenomenon_id=phenomenon_id,
            description=description,
            observed_context=context,
            existing_labels=tuple(labels),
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
) -> LexicalCandidate:
    """Create a traceable proposal without asserting dictionary acceptance."""
    normalized = normalize_term(term)
    for field_name, value in (("definition", definition), ("formation", formation),
                              ("context", context)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name}_must_be_non_empty_text")
    if status not in VALID_STATUSES:
        raise ValueError("unsupported_candidate_status")
    related = tuple(str(value).strip() for value in related_terms)
    enabled = tuple(str(value).strip() for value in possibilities)
    if any(not value for value in related + enabled):
        raise ValueError("related_terms_and_possibilities_must_be_non_empty")
    known = {normalize_term(value) for value in known_terms}
    novelty = ("present_in_supplied_local_lexicon" if normalized in known
               else "not_found_in_supplied_local_lexicon")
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
    created = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    record_hash = _digest(identity)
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
        created_at_utc=created,
        record_sha256=record_hash,
    )


def candidate_to_dict(candidate: LexicalCandidate) -> dict:
    """Return a JSON-ready record while preserving the evidence boundary."""
    return asdict(candidate)


def evaluate_generativity(candidate: LexicalCandidate) -> dict:
    """Return transparent descriptive indicators, not a scientific validity score."""
    return {
        "candidate_id": candidate.candidate_id,
        "declared_possibility_count": len(candidate.possibilities),
        "has_context": bool(candidate.context),
        "has_formation_explanation": bool(candidate.formation),
        "novelty_status": candidate.novelty_status,
        "interpretation": (
            "descriptive_proposal_only; corpus novelty, comprehension and "
            "causal generativity require separate studies"
        ),
    }
