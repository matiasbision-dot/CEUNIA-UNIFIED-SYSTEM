"""Run a deterministic synthetic-only Ω11 rubric calibration smoke test."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ceunia.omega11_calibration import analyze_ratings, make_synthetic_cases

REPORT_PATH = Path("/tmp/ceunia_omega11_rubric_calibration_synthetic_report.json")


def main() -> None:
    cases = make_synthetic_cases(n_cases=100, seed=1101, noise_rate=0.12)
    report = analyze_ratings(cases)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "n_cases": report["n_cases"],
        "dimensions": {
            key: {
                "n_joint": value["n_joint"],
                "exact_agreement": value["exact_agreement"],
                "within_one_agreement": value["within_one_agreement"],
                "quadratic_weighted_cohens_kappa": value["quadratic_weighted_cohens_kappa"],
            }
            for key, value in report["dimensions"].items()
        },
        "flagged_case_count": len(report["flagged_cases"]),
        "report_path": str(REPORT_PATH),
        "human_rater_reliability_validated": report["human_rater_reliability_validated"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
