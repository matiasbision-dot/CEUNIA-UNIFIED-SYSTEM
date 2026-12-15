"""Synthetic-only calibration utilities for the proposed CEUNIA Ω11 rubric.

This module measures pairwise ordinal agreement. It does not validate real raters,
the rubric's construct validity, human outcomes, consciousness, or autonomy.
"""
from __future__ import annotations

import math
import random
from collections import Counter
from typing import Any, Mapping, Sequence

DIMENSIONS = ("D1", "D2", "D3", "D4", "D5")
SYNTHETIC_ONLY = "SYNTHETIC_PIPELINE_CHECK_NOT_HUMAN_RATER_VALIDATION"


def _valid_rating(value: Any) -> bool:
    return value is None or (
        not isinstance(value, bool) and isinstance(value, int) and 1 <= value <= 5
    )


def weighted_cohens_kappa(
    ratings_a: Sequence[int | None], ratings_b: Sequence[int | None], *, categories: int = 5
) -> dict[str, Any]:
    """Quadratic-weighted Cohen kappa; None is missing, never a sixth category."""
    if len(ratings_a) != len(ratings_b):
        raise ValueError("rating_sequences_must_have_equal_length")
    if isinstance(categories, bool) or not isinstance(categories, int) or categories < 2:
        raise ValueError("categories_must_be_integer_at_least_two")
    pairs = []
    for a, b in zip(ratings_a, ratings_b):
        if not _valid_rating(a) or not _valid_rating(b):
            raise ValueError("ratings_must_be_integers_1_to_5_or_none")
        if a is not None and b is not None:
            if a > categories or b > categories:
                raise ValueError("rating_exceeds_category_count")
            pairs.append((a, b))
    n = len(pairs)
    if n == 0:
        return {"kappa": None, "n_joint": 0, "reason": "no_jointly_rated_items"}
    observed = sum(((a - b) / (categories - 1)) ** 2 for a, b in pairs) / n
    counts_a = Counter(a for a, _ in pairs)
    counts_b = Counter(b for _, b in pairs)
    expected = sum(
        counts_a[i] * counts_b[j] / (n * n)
        * ((i - j) / (categories - 1)) ** 2
        for i in range(1, categories + 1)
        for j in range(1, categories + 1)
    )
    if math.isclose(expected, 0.0, abs_tol=1e-15):
        return {"kappa": None, "n_joint": n, "reason": "expected_disagreement_is_zero"}
    return {"kappa": 1.0 - observed / expected, "n_joint": n, "reason": None}


def analyze_ratings(
    records: Sequence[Mapping[str, Any]], *, dimensions: Sequence[str] = DIMENSIONS
) -> dict[str, Any]:
    """Analyze independent rater pairs; preserve missingness and case-level flags."""
    if not isinstance(records, (list, tuple)) or not records:
        raise ValueError("records_required")
    result = {}
    flagged = []
    for dimension in dimensions:
        seen = set()
        a_values, b_values = [], []
        for record in records:
            if not isinstance(record, Mapping):
                raise ValueError("each_record_must_be_mapping")
            case_id = record.get("case_id")
            if not isinstance(case_id, str) or not case_id.strip():
                raise ValueError("case_id_required")
            if case_id in seen:
                raise ValueError("duplicate_case_id")
            seen.add(case_id)
            ratings = record.get("ratings")
            if not isinstance(ratings, Mapping) or not isinstance(ratings.get("rater_a"), Mapping) or not isinstance(ratings.get("rater_b"), Mapping):
                raise ValueError("two_rater_dimension_maps_required")
            a, b = ratings["rater_a"].get(dimension), ratings["rater_b"].get(dimension)
            if not _valid_rating(a) or not _valid_rating(b):
                raise ValueError("ratings_must_be_integers_1_to_5_or_none")
            a_values.append(a)
            b_values.append(b)
        jointly = [(a, b) for a, b in zip(a_values, b_values) if a is not None and b is not None]
        n = len(jointly)
        exact = sum(a == b for a, b in jointly)
        within_one = sum(abs(a - b) <= 1 for a, b in jointly)
        kappa = weighted_cohens_kappa(a_values, b_values)
        result[dimension] = {
            "n_cases": len(records),
            "n_joint": n,
            "missing_rater_a": sum(x is None for x in a_values),
            "missing_rater_b": sum(x is None for x in b_values),
            "exact_agreement": exact / n if n else None,
            "within_one_agreement": within_one / n if n else None,
            "quadratic_weighted_cohens_kappa": kappa["kappa"],
            "kappa_reason": kappa["reason"],
            "confusion_matrix_1_to_5": [
                [sum(a == i and b == j for a, b in jointly) for j in range(1, 6)]
                for i in range(1, 6)
            ],
        }
        for record, a, b in zip(records, a_values, b_values):
            if a is None or b is None or (a is not None and b is not None and abs(a - b) > 1):
                flagged.append({"case_id": record["case_id"], "dimension": dimension,
                                "reason": "missing_rating" if a is None or b is None else "difference_over_one"})
    return {
        "schema": "CEUNIA-OMEGA11-CALIBRATION-1.0",
        "status": SYNTHETIC_ONLY,
        "n_cases": len(records),
        "dimensions": result,
        "flagged_cases": flagged,
        "threshold_applied": False,
        "human_rater_reliability_validated": False,
        "limitations": [
            "Synthetic ratings test calculation and reporting paths only.",
            "No human evaluators or participant data are included.",
            "Kappa may be undefined when expected disagreement is zero.",
            "No universal acceptance threshold is imposed; it must be justified and preregistered.",
            "NO EVALUABLE is represented as missing, not as an ordinal score.",
        ],
    }


def make_synthetic_cases(*, n_cases: int = 40, seed: int = 1101, noise_rate: float = 0.12) -> list[dict[str, Any]]:
    """Deterministic fixture generator with controlled disagreement and missingness."""
    if isinstance(n_cases, bool) or not isinstance(n_cases, int) or n_cases < 1:
        raise ValueError("n_cases_must_be_positive_integer")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed_must_be_integer")
    if isinstance(noise_rate, bool) or not isinstance(noise_rate, (int, float)) or not math.isfinite(noise_rate) or not 0 <= noise_rate <= 1:
        raise ValueError("noise_rate_must_be_between_zero_and_one")
    rng = random.Random(seed)
    records = []
    for index in range(n_cases):
        a_map, b_map = {}, {}
        for dimension_index, dimension in enumerate(DIMENSIONS):
            gold = 1 + ((index + dimension_index) % 5)
            a = gold
            b = gold
            if rng.random() < noise_rate:
                b = max(1, min(5, gold + rng.choice((-2, -1, 1, 2))))
            if rng.random() < noise_rate / 4:
                (a_map if rng.random() < 0.5 else b_map)[dimension] = None
            a_map.setdefault(dimension, a)
            b_map.setdefault(dimension, b)
        records.append({"case_id": f"synthetic-{index:04d}",
                        "ratings": {"rater_a": a_map, "rater_b": b_map}})
    return records
