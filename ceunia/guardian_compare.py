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
# Low-information terms are retained in field similarity for transparency,
# but cannot independently satisfy the distinct-evidence gate.
GENERIC_EVIDENCE_TERMS = {
    "cambios", "datos", "estado", "general", "gestion", "informacion",
    "modelos", "observar", "organizar", "procesos", "registrar", "registro",
    "sistema", "changes", "data", "general", "information", "management",
    "models", "observe", "organize", "processes", "record", "records",
    "state", "system",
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


def compare_concepts(left, right, *, minimum_evidence_tokens=3,
                     minimum_similarity_score=0.30):
    """Return explainable retrieval signals and abstain when evidence is thin.

    Weighted score: label 15%, definition 35%, relations 25%, role 15%,
    dependencies 10%. Candidate status requires both enough distinct
    non-generic shared terms and a minimum weighted score. Thresholds are
    conservative heuristics, not calibrated probabilities.
    """
    _validate(left)
    _validate(right)
    if left["concept_id"] == right["concept_id"]:
        raise ComparisonError("concept IDs must differ for a comparison")
    if not isinstance(minimum_evidence_tokens, int) or isinstance(minimum_evidence_tokens, bool) or minimum_evidence_tokens < 1:
        raise ComparisonError("minimum_evidence_tokens must be a positive integer")
    if (not isinstance(minimum_similarity_score, (int, float))
            or isinstance(minimum_similarity_score, bool)
            or not 0 <= minimum_similarity_score <= 1):
        raise ComparisonError("minimum_similarity_score must be a number between 0 and 1")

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

    evidence_terms = matched_terms - GENERIC_EVIDENCE_TERMS
    evidence_count = len(evidence_terms)
    enough_tokens = evidence_count >= minimum_evidence_tokens
    enough_similarity = weighted >= minimum_similarity_score
    candidate = enough_tokens and enough_similarity
    status = "CANDIDATE_FOR_REVIEW" if candidate else "INSUFFICIENT_EVIDENCE"
    return {
        "schema": "guardian-omega-comparison-v0.2",
        "left_concept_id": left["concept_id"],
        "right_concept_id": right["concept_id"],
        "heuristic_score": round(weighted, 4) if candidate else None,
        "raw_similarity_score": round(weighted, 4),
        "minimum_similarity_score": minimum_similarity_score,
        "field_scores": details,
        "matched_terms": sorted(matched_terms),
        "evidence_terms": sorted(evidence_terms),
        "evidence_token_count": evidence_count,
        "status": status,
        "interpretation": (
            "Retrieval signal only; thresholds are uncalibrated heuristics. "
            "Does not establish shared origin, copying, authorship, priority, "
            "intent or legal infringement."
        ),
        "alternative_explanations_required": True,
    }
