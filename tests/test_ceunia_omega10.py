import unittest
from datetime import datetime, timezone, timedelta

from ceunia.omega10 import Omega10Protocol, evaluate_paired_conditions, CONDITIONS


NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)
HASH = "a" * 64


def protocol(**changes):
    fields = dict(
        protocol_id="OMEGA10-PILOT-001",
        preregistered_at=NOW,
        first_observation_at=NOW + timedelta(minutes=1),
        task_definition="Complete the same bounded coordination task",
        primary_metric="task_completion_seconds",
        metric_direction="minimize",
        minimum_blocks=30,
        assignment_method="randomized order within matched blocks",
        randomization_recorded=True,
        environment_version="sandbox-1",
        analysis_plan="paired differences versus HUMAN_ONLY",
        consent_for_human_participation=True,
        privacy_plan="pseudonymous block IDs; no direct identifiers",
        stopping_rule="stop on consent withdrawal, safety event, or data integrity failure",
    )
    fields.update(changes)
    return Omega10Protocol(**fields)


def blocks(n=30):
    result = []
    for i in range(n):
        result.append({
            "block_id": f"block-{i}",
            "outcomes": {
                "HUMAN_ONLY": 10.0,
                "AI_ONLY": 8.0,
                "HUMAN_AI": 7.0,
                "HUMAN_AI_ENVIRONMENT": 6.0,
            },
        })
    return result


class Omega10ProtocolTests(unittest.TestCase):
    def test_preregistration_must_precede_observation(self):
        with self.assertRaisesRegex(ValueError, "preregistered_before"):
            protocol(preregistered_at=NOW + timedelta(days=1))

    def test_minimum_sample_is_thirty_matched_blocks(self):
        with self.assertRaisesRegex(ValueError, "at_least_30"):
            protocol(minimum_blocks=29)

    def test_randomization_must_be_recorded(self):
        with self.assertRaisesRegex(ValueError, "randomization"):
            protocol(randomization_recorded=False)

    def test_all_four_conditions_are_required(self):
        data = blocks()
        data[0]["outcomes"].pop("AI_ONLY")
        with self.assertRaisesRegex(ValueError, "exactly_the_four"):
            evaluate_paired_conditions(protocol(), data, data_kind="synthetic", data_hashes=[HASH])

    def test_duplicate_blocks_rejected(self):
        data = blocks()
        data[1]["block_id"] = data[0]["block_id"]
        with self.assertRaisesRegex(ValueError, "duplicated"):
            evaluate_paired_conditions(protocol(), data, data_kind="synthetic", data_hashes=[HASH])

    def test_human_pilot_requires_consent(self):
        with self.assertRaisesRegex(ValueError, "prior_consent"):
            evaluate_paired_conditions(
                protocol(consent_for_human_participation=False),
                blocks(), data_kind="human_pilot", data_hashes=[HASH],
            )

    def test_comparisons_are_paired_and_descriptive_only(self):
        result = evaluate_paired_conditions(
            protocol(), blocks(), data_kind="synthetic", data_hashes=[HASH]
        )
        self.assertEqual(result["status"], "DESCRIPTIVE_ONLY")
        self.assertEqual(result["blocks"], 30)
        self.assertEqual(result["condition_summaries"]["HUMAN_AI_ENVIRONMENT"]["mean"], 6.0)
        self.assertEqual(
            result["paired_comparisons_vs_human_only"]["HUMAN_AI_ENVIRONMENT_vs_HUMAN_ONLY"]["mean_improvement"],
            4.0,
        )
        self.assertFalse(result["causal_claim_permitted"])
        self.assertFalse(result["autonomy_change_permitted"])
        self.assertFalse(result["subjective_consciousness_assessed"])

    def test_data_hash_required(self):
        with self.assertRaisesRegex(ValueError, "data_hashes_required"):
            evaluate_paired_conditions(protocol(), blocks(), data_kind="synthetic", data_hashes=[])

    def test_bad_metric_rejected(self):
        data = blocks()
        data[0]["outcomes"]["AI_ONLY"] = float("nan")
        with self.assertRaisesRegex(ValueError, "finite_numeric"):
            evaluate_paired_conditions(protocol(), data, data_kind="synthetic", data_hashes=[HASH])

    def test_invalid_data_kind_rejected(self):
        with self.assertRaisesRegex(ValueError, "data_kind"):
            evaluate_paired_conditions(protocol(), blocks(), data_kind="live", data_hashes=[HASH])


if __name__ == "__main__":
    unittest.main()
