import json
import unittest

from ceunia.artifact_import import (
    import_evidence_records, import_neogenesis_replay_report,
)
from ceunia.learning_continuum import EvidenceRecord, MetricDirection
from ceunia.neogenesis_runtime import EvidenceLevel, NeogenesisRuntime


def rec(record_id, module, value, *, group="g1", scope="synthetic",
        domain="forecast", family="series", protocol="v1", metric="mae",
        unit="error"):
    return EvidenceRecord(
        record_id=record_id, module=module, domain=domain,
        task_family=family, protocol=protocol, comparison_group=group,
        metric=metric, value=value, unit=unit,
        direction=MetricDirection.LOWER, sample_size=8,
        evidence_level=EvidenceLevel.VERIFIED, scope=scope,
        observed_at="2026-12-14T00:00:00Z",
        evidence_refs=("report_sha256:" + "a" * 64,),
        limitations=("synthetic fixture",),
    )


class ArtifactImportTests(unittest.TestCase):
    def test_import_records_observations_assessment_and_pa(self):
        runtime = NeogenesisRuntime()
        summary = import_evidence_records(
            runtime,
            [rec("base", "forecast:Core", 0.20),
             rec("candidate", "forecast:MetaPotercia", 0.19)],
            occurred_at="2026-12-14T00:01:00Z",
            event_prefix="test-import",
            source_artifact_refs=("github_artifact_id:123",),
        )
        self.assertEqual(summary.observations_imported, 2)
        self.assertEqual(summary.evaluations_imported, 1)
        self.assertEqual(summary.pa_checkpoints_imported, 1)
        self.assertTrue(runtime.verify_chain())
        self.assertEqual([e.kind for e in runtime.events],
                         ["observation", "observation", "evaluation", "punto_albedrio"])
        pa = json.loads(runtime.events[-1].content)
        self.assertEqual(pa["decision"], "wait")
        self.assertFalse(any(e.kind == "action_result" for e in runtime.events))

    def test_exact_reimport_is_idempotent(self):
        runtime = NeogenesisRuntime()
        rows = [rec("base", "forecast:Core", 0.20),
                rec("candidate", "forecast:MetaPotercia", 0.19)]
        args = dict(occurred_at="2026-12-14T00:01:00Z",
                    event_prefix="test-idempotent")
        first = import_evidence_records(runtime, rows, **args)
        second = import_evidence_records(runtime, rows, **args)
        self.assertEqual(first.observations_imported, 2)
        self.assertEqual(second.observations_imported, 0)
        self.assertEqual(second.observations_skipped, 2)
        self.assertEqual(second.evaluations_imported, 0)
        self.assertEqual(second.pa_checkpoints_imported, 0)
        self.assertEqual(len(runtime.events), 4)
        self.assertTrue(runtime.verify_chain())

    def test_reimport_collision_is_rejected(self):
        runtime = NeogenesisRuntime()
        args = dict(occurred_at="2026-12-14T00:01:00Z",
                    event_prefix="test-collision")
        import_evidence_records(runtime, [rec("base", "forecast:Core", 0.20)], **args)
        with self.assertRaisesRegex(ValueError, "collision"):
            import_evidence_records(runtime, [rec("base", "forecast:Core", 0.25)], **args)

    def test_potercia_core_is_compared_to_variants_not_reference_baseline(self):
        runtime = NeogenesisRuntime()
        summary = import_evidence_records(
            runtime,
            [rec("reference", "potercia:Baseline", 0.21),
             rec("core", "potercia:Core", 0.20),
             rec("meta", "potercia:Core+MetaPotercia", 0.19)],
            occurred_at="2026-12-14T00:01:00Z", event_prefix="test-potercia-arms",
        )
        self.assertEqual(summary.assessments, 1)
        evaluations = [e for e in runtime.events if e.kind == "evaluation"]
        payload = json.loads(evaluations[0].content)
        self.assertEqual(payload["baseline_record"], "core")
        self.assertEqual(payload["candidate_record"], "meta")

    def test_cross_cohort_records_are_not_compared(self):
        runtime = NeogenesisRuntime()
        summary = import_evidence_records(
            runtime,
            [rec("base", "forecast:Core", 0.20, group="seed-0-31"),
             rec("candidate", "forecast:MetaPotercia", 0.19, group="seed-32-63")],
            occurred_at="2026-12-14T00:01:00Z", event_prefix="test-cohorts",
        )
        self.assertEqual(summary.observations_imported, 2)
        self.assertEqual(summary.assessments, 0)
        self.assertEqual(summary.pa_checkpoints_imported, 0)


    def test_source_artifact_refs_are_scoped_to_their_evidence_family(self):
        runtime = NeogenesisRuntime()
        pacr_ref = "github_artifact_id:pacr"
        pot_original = "github_artifact_id:potercia-original"
        pot_replication = "github_artifact_id:potercia-replication"
        import_evidence_records(
            runtime,
            [
                rec("pacr-base", "pacr_v04:single_online_logistic", 0.20,
                    domain="classification", family="drift", protocol="pacr-v04",
                    metric="log_loss", unit="nats"),
                rec("pacr-candidate", "pacr_v04:adaptive_ensemble", 0.19,
                    domain="classification", family="drift", protocol="pacr-v04",
                    metric="log_loss", unit="nats"),
                rec("pot-core", "potercia_v2:Core", 0.30,
                    domain="forecasting", family="selection", protocol="potercia-v2"),
            ],
            occurred_at="2026-12-14T00:01:00Z",
            event_prefix="test-provenance",
            source_artifact_refs_by_module={
                "pacr_v04": (pacr_ref,),
                "potercia_v2": (pot_original, pot_replication),
            },
        )
        observations = [e for e in runtime.events if e.kind == "observation"]
        by_id = {json.loads(e.content)["record_id"]: json.loads(e.content)
                 for e in observations}
        self.assertEqual(by_id["pacr-base"]["source_artifact_refs"], [pacr_ref])
        self.assertEqual(by_id["pacr-candidate"]["source_artifact_refs"], [pacr_ref])
        self.assertEqual(set(by_id["pot-core"]["source_artifact_refs"]),
                         {pot_original, pot_replication})
        self.assertNotIn(pot_original, by_id["pacr-base"]["source_artifact_refs"])
        self.assertNotIn(pacr_ref, by_id["pot-core"]["source_artifact_refs"])
        evaluations = [e for e in runtime.events if e.kind == "evaluation"]
        self.assertEqual(len(evaluations), 1)
        evaluation_refs = set(evaluations[0].evidence_refs)
        self.assertIn(pacr_ref, evaluation_refs)
        self.assertNotIn(pot_original, evaluation_refs)

    def test_replay_report_digest_and_claim_boundary(self):
        payload = {
            "benchmark": "neogenesis-pa-deterministic-replay-v1",
            "event_count": 12, "punto_albedrio_checkpoints": 4,
            "decision_distribution": {"continue": 1, "transform": 1, "wait": 1, "stop": 1},
            "negative_evidence_preserved": True, "hash_chain_valid": True,
            "checks_passed": True, "scope": "synthetic_software_behavior_only",
            "limitations": ["synthetic fixtures only"],
            "jsonl_sha256": "b" * 64,
        }
        import hashlib
        payload["report_sha256"] = hashlib.sha256(
            json.dumps({k: v for k, v in payload.items() if k != "report_sha256"},
                       sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False).encode("utf-8")
        ).hexdigest()
        runtime = NeogenesisRuntime()
        added = import_neogenesis_replay_report(
            runtime, payload, occurred_at="2026-12-14T00:01:00Z",
        )
        self.assertTrue(added)
        event = runtime.events[0]
        self.assertEqual(event.kind, "observation")
        self.assertIn("replay_integrity_only", event.content)
        self.assertTrue(runtime.verify_chain())


if __name__ == "__main__":
    unittest.main()
