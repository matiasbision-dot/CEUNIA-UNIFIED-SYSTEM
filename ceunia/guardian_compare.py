"""Explainable local candidate comparison for GUARDIÁN Ω Phase B.

This is a deterministic lexical/structural heuristic, not an embedding model,
semantic understanding system, authorship detector, or plagiarism verdict.
"""
from __future__ import annotations

import re
import unicodedata

TOKEN_RE = re.compile(r"[a-z0-9]+", re.IGNORECASE)
STOP_WORDS = {
    "a", "al", "algo", "ante", "como", "con", "de", "del", "desde", "e",
    "el", "en", "entre", "es", "esta", "este", "la", "las", "lo", "los",
    "mas", "o", "para", "por", "que", "se", "sin", "su", "sus", "un",
    "una", "unas", "uno", "unos", "y",
}


class ComparisonError(ValueError):
    """Invalid or incomplete concept record."""


def _tokens(value):
    normalized = unicodedata.normalize("NFKD", str(value).casefold())
    ascii_text = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return [token for token in TOKEN_RE.findall(ascii_text)
            if token not in STOP_WORDS and len(token) > 1]


def _jaccard(left, right):
    a, b = set(left), set(right)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _validate(record):
    if not isinstance(record, dict):
        raise ComparisonError("concept record must be a dictionary")
    for field in ("concept_id", "label", "definition", "architectural_role", "version"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise ComparisonError(f"{field} is required")
    for field in ("relations", "dependencies"):
        value = record.get(field, [])
        if not isinstance(value, list) or any(not isinstance(x, str) for x in value):
            raise ComparisonError(f"{field} must be a list of strings")


def compare_concepts(left, right, *, minimum_evidence_tokens=3):
    """Return explainable similarity signals and abstain when evidence is thin.

    Weighted score: label 15%, definition 35%, relations 25%, role 15%,
    dependencies 10%. The score is a retrieval heuristic, never an authorship
    probability. Common vocabulary and independent origin remain possible.
    """
    _validate(left)
    _validate(right)
    if left["concept_id"] == right["concept_id"]:
        raise ComparisonError("concept IDs must differ for a comparison")
    if not isinstance(minimum_evidence_tokens, int) or isinstance(minimum_evidence_tokens, bool) or minimum_evidence_tokens < 1:
        raise ComparisonError("minimum_evidence_tokens must be a positive integer")

    fields = {
        "label": (0.15, _tokens(left["label"]), _tokens(right["label"])),
        "definition": (0.35, _tokens(left["definition"]), _tokens(right["definition"])),
        "relations": (0.25, _tokens(" ".join(left.get("relations", []))),
                     _tokens(" ".join(right.get("relations", [])))),
        "architectural_role": (0.15, _tokens(left["architectural_role"]),
                               _tokens(right["architectural_role"])),
        "dependencies": (0.10, _tokens(" ".join(left.get("dependencies", []))),
                        _tokens(" ".join(right.get("dependencies", [])))),
    }
    details = {}
    weighted = 0.0
    matched_terms = set()
    for name, (weight, a, b) in fields.items():
        score = _jaccard(a, b)
        details[name] = round(score, 4)
        weighted += weight * score
        matched_terms.update(set(a) & set(b))

    # Count distinct shared terms, not field-level repetitions. This prevents
    # one generic word repeated across fields from satisfying the evidence gate.
    evidence_count = len(matched_terms)
    enough = evidence_count >= minimum_evidence_tokens
    status = "CANDIDATE_FOR_REVIEW" if enough else "INSUFFICIENT_EVIDENCE"
    return {
        "schema": "guardian-omega-comparison-v0.1",
        "left_concept_id": left["concept_id"],
        "right_concept_id": right["concept_id"],
        "heuristic_score": round(weighted, 4) if enough else None,
        "field_scores": details,
        "matched_terms": sorted(matched_terms),
        "evidence_token_count": evidence_count,
        "status": status,
        "interpretation": (
            "Retrieval signal only; does not establish shared origin, copying, "
            "authorship, priority, intent or legal infringement."
        ),
        "alternative_explanations_required": True,
    }
