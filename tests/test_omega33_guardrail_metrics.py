import unittest
import pandas as pd
from experiments.CEUNIA_METAPOTERCIA_OMEGA33_GUARDRAIL_RUNNER import (
    derive_guardrail_evidence, cvar95_downside,
)


class Omega33GuardrailTests(unittest.TestCase):
    def frame(self, include_inertia=True):
        rows = []
        for seed in range(20):
            for arm, mae, runtime in [
                ("Core", 1.0, 0.010),
                ("Core+MetaPotercia", 0.90, 0.011),
            ]:
                rows.append({
                    "family": "delayed_coupling", "seed": seed, "arm": arm,
                    "MAE": mae, "runtime_seconds": runtime,
                    "inertia_ratio": 0.25 if include_inertia else float("nan"),
                })
        return pd.DataFrame(rows)

    def test_guardrails_are_measured_and_paired(self):
        result = derive_guardrail_evidence(self.frame(), bootstrap_reps=500)
        row = result.iloc[0]
        self.assertEqual(row.seed_count, 20)
        self.assertAlmostEqual(row.mean_relative_gain, 0.10)
        self.assertAlmostEqual(row.incremental_cost, 0.10, places=6)
        self.assertAlmostEqual(row.risk, 0.0)
        self.assertAlmostEqual(row.inertia, 0.25)
        self.assertEqual(row.selector_status, "READY_FOR_OMEGA32_REPLAY")

    def test_sample_count_uses_configured_step_horizon(self):
        result = derive_guardrail_evidence(self.frame(), steps=420, bootstrap_reps=500)
        self.assertEqual(int(result.iloc[0].sample_count), 20 * (420 - 320))

    def test_invalid_step_horizon_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "steps_must_exceed_oos_start"):
            derive_guardrail_evidence(self.frame(), steps=320, bootstrap_reps=500)

    def test_missing_inertia_is_not_imputed(self):
        result = derive_guardrail_evidence(self.frame(False), bootstrap_reps=500)
        self.assertTrue(pd.isna(result.iloc[0].inertia))
        self.assertEqual(result.iloc[0].selector_status, "ABSTAIN_MISSING_INERTIA")

    def test_cvar_uses_worst_five_percent_downside(self):
        self.assertAlmostEqual(cvar95_downside([0.1, 0.1, 0.1, -0.2, -0.4]), 0.4)

    def test_risk_is_bounded_to_selector_contract(self):
        gains = [-3.0, -2.0, -1.0, 0.1, 0.2]
        self.assertGreater(cvar95_downside(gains), 1.0)
        result = derive_guardrail_evidence(self.frame(), bootstrap_reps=500)
        self.assertLessEqual(float(result.iloc[0].risk), 1.0)

    def test_duplicate_episode_rejected(self):
        frame = self.frame()
        frame = pd.concat([frame, frame.iloc[[0]]], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "duplicate_family_seed_arm"):
            derive_guardrail_evidence(frame, bootstrap_reps=500)

    def test_missing_required_column_rejected(self):
        frame = self.frame().drop(columns=["runtime_seconds"])
        with self.assertRaisesRegex(ValueError, "missing_columns"):
            derive_guardrail_evidence(frame, bootstrap_reps=500)


if __name__ == "__main__":
    unittest.main()
