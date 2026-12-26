"""Run the hand-curated GUARDIÁN Ω retrieval benchmark.

Metrics describe this small synthetic fixture only. They are not evidence of
real-world semantic performance, authorship, plagiarism, or provenance.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from ceunia.guardian_compare import compare_concepts

DATA_PATH = Path(__file__).with_name("guardian_review_benchmark_v0_2.json")


def evaluate(dataset):
    cases = dataset.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("benchmark must contain a non-empty cases list")

    tp = fp = fn = abstain = positive_abstain = negative_abstain = 0
    details = []
    for case in cases:
        expected = case["expected_candidate"]
        result = compare_concepts(case["left"], case["right"])
        predicted = result["status"] == "CANDIDATE_FOR_REVIEW"
        if predicted and expected:
            tp += 1
        elif predicted and not expected:
            fp += 1
        else:
            # INSUFFICIENT_EVIDENCE is abstention, not a negative verdict.
            abstain += 1
            if expected:
                positive_abstain += 1
                fn += 1
            else:
                negative_abstain += 1
        details.append({
            "case_id": case["case_id"],
            "group": case["group"],
            "expected_candidate": expected,
            "predicted_candidate": predicted,
            "status": result["status"],
            "heuristic_score": result["heuristic_score"],
            "matched_terms": result["matched_terms"],
            "review_note": case.get("review_note"),
        })

    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    # The comparator has no explicit negative-decision state, so specificity
    # cannot be estimated. Do not misclassify negative-case abstentions as TN.
    specificity = None
    coverage = (tp + fp) / len(cases)
    return {
        "schema": "guardian-omega-benchmark-report-v0.2",
        "dataset_status": dataset.get("status", "UNSPECIFIED"),
        "case_count": len(cases),
        "confusion": {"true_positive": tp, "false_positive": fp,
                      "true_negative": None, "false_negative": fn},
        "precision": precision,
        "recall": recall,
        "specificity": specificity,
        "candidate_coverage": coverage,
        "abstention_count": abstain,
        "positive_abstention_count": positive_abstain,
        "negative_abstention_count": negative_abstain,
        "abstention_rate": abstain / len(cases),
        "cases": details,
        "interpretation": (
            "Descriptive results for a tiny hand-curated synthetic tuning fixture only. "
            "Not externally validated or held out. Abstentions are not negative verdicts; "
            "specificity is unavailable because the comparator has no explicit reject state. "
            "Not evidence of authorship, copying, plagiarism or legal provenance."
        ),
    }


if __name__ == "__main__":
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    print(json.dumps(evaluate(data), ensure_ascii=False, indent=2))
