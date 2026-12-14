import hashlib
import json
import unittest

from ceunia.evidence_adapters import adapt_pacr_v04, adapt_potercia_v2_reports
from ceunia.learning_continuum import AssessmentStatus, assess_pair


def seal(report, field):
    payload = dict(report)
    payload.pop(field, None)
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                     allow_nan=False).encode("utf-8")
    report[field] = hashlib.sha256(raw).hexdigest()
    return report


def pacr_fixture():
    rows = []
    for seed, baseline, adaptive in ((10, 0.50, 0.45), (11, 0.60, 0.55)):
        rows.append({
            "seed": seed,
            "models": {
                "single_online_logistic": {"mean_log_loss": baseline, "hash_chain_valid": True},
                "adaptive_ensemble": {"mean_log_loss": adaptive, "hash_chain_valid": True},
            },
        })
    return seal({
        "version": "CEUNIA-E-PACR-0.4",
        "dataset": "synthetic_nonstationary_stream",
        "seed_start": 10, "seeds": 2, "observations_per_seed": 3000,
        "real_world_predictive_claim": False, "all_hash_chains_valid": True,
        "raw_seed_results": rows,
    }, "report_sha256")


def potercia_fixture(seeds, offset=0.0, version="2.0.0-protocol"):
    arm_mae = {
        "Baseline": 0.52,
        "Core": 0.50,
        "Core+Potercia": 0.501,
        "Core+MetaPotercia": 0.49,
        "Core+Potercia+MetaPotercia": 0.499,
    }
    arms = tuple(arm_mae)
    per_seed = {}
    for arm in arms:
        per_seed[arm] = [
            {"seed": seed, "mae": arm_mae[arm] + offset + i * 0.001,
             "mse": arm_mae[arm] + 0.2 + offset + i * 0.001}
            for i, seed in enumerate(seeds)
        ]
    protocol = {
        "version": version, "seeds": list(seeds), "n": 720,
        "train_end": 360, "validation_end": 520, "oos_start": 520,
        "arms": list(arms), "future_leakage": False,
        "hyperparameters_frozen": True,
        "hyperparameters_tuned_on_replication": False,
        "formulas_weights_windows_and_candidate_logic_changed": False,
    }
    return seal({"protocol": protocol, "per_seed": per_seed}, "result_sha256")


class PacrAdapterTests(unittest.TestCase):
    def test_adapts_seed_level_log_loss_and_preserves_synthetic_scope(self):
        records = adapt_pacr_v04(pacr_fixture(), observed_at="2026-12-14T00:00:00Z")
        baseline = next(r for r in records if r.module.endswith("single_online_logistic"))
        candidate = next(r for r in records if r.module.endswith("adaptive_ensemble"))
        self.assertEqual(baseline.value, 0.55)
        self.assertEqual(candidate.value, 0.5)
        self.assertEqual(candidate.sample_size, 2)
        self.assertEqual(assess_pair(baseline, candidate).status, AssessmentStatus.SYNTHETIC_ONLY)

    def test_rejects_tampered_report(self):
        report = pacr_fixture()
        report["raw_seed_results"][0]["models"]["adaptive_ensemble"]["mean_log_loss"] = 0.01
        with self.assertRaisesRegex(ValueError, "digest_mismatch"):
            adapt_pacr_v04(report, observed_at="2026-12-14T00:00:00Z")


class PoterciaAdapterTests(unittest.TestCase):
    def test_pools_disjoint_original_and_replication_seed_blocks(self):
        original = potercia_fixture(range(0, 3))
        replication = potercia_fixture(range(3, 6), offset=0.1,
                                       version="2.0.0-independent-replication")
        records = adapt_potercia_v2_reports(
            [original, replication], observed_at="2026-12-14T00:00:00Z")
        core = next(r for r in records if r.module == "potercia_v2:Core" and r.metric == "mae")
        meta = next(r for r in records if r.module == "potercia_v2:Core+MetaPotercia" and r.metric == "mae")
        self.assertEqual(core.sample_size, 6)
        self.assertEqual(core.comparison_group, meta.comparison_group)
        self.assertEqual(assess_pair(core, meta).status, AssessmentStatus.SYNTHETIC_ONLY)

    def test_rejects_overlapping_seed_sets(self):
        a = potercia_fixture(range(0, 3))
        b = potercia_fixture(range(2, 5), version="2.0.0-independent-replication")
        with self.assertRaisesRegex(ValueError, "overlap"):
            adapt_potercia_v2_reports([a, b], observed_at="2026-12-14T00:00:00Z")

    def test_rejects_tampered_report(self):
        report = potercia_fixture(range(0, 3))
        report["per_seed"]["Core"][0]["mae"] = 999
        with self.assertRaisesRegex(ValueError, "digest_mismatch"):
            adapt_potercia_v2_reports([report], observed_at="2026-12-14T00:00:00Z")


if __name__ == "__main__":
    unittest.main()
