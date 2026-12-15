import os
import sqlite3
import tempfile
import unittest

from core.runtime import CEUNIAEngine
from ceunia.affectia import OperationalSignals


ALL_STRAIN_FIELDS = (
    "resource_pressure", "interruption_rate", "repeated_error_rate",
    "uncertainty", "data_loss",
)


class RuntimeAffectiaIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.temp.name, "runtime.sqlite3")
        self.engine = CEUNIAEngine(self.db)

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def signals(*, quality=0.9, errors=0.0, interruptions=0.0,
                safety=1.0, uncertainty=0.0, data_loss=0.0):
        return OperationalSignals(
            task_success=quality,
            coherence=quality,
            evidence_quality=quality,
            safety_compliance=safety,
            stability=quality,
            repeated_error_rate=errors,
            interruption_rate=interruptions,
            uncertainty=uncertainty,
            data_loss=data_loss,
            resource_pressure=0.0,
            observed_fields=ALL_STRAIN_FIELDS,
        )

    def test_first_observation_is_persisted_as_initial(self):
        result = self.engine.record_affective_observation(self.signals())
        self.assertEqual(result["meta_reflection"]["trend"], "initial")
        self.assertEqual(result["persistence"], "metadata_only")
        self.assertEqual(len(self.engine.affective_history()), 1)

    def test_unobserved_strain_is_persisted_as_unknown(self):
        signals = OperationalSignals(
            task_success=0.9, coherence=0.9, evidence_quality=0.9,
            safety_compliance=1.0, stability=0.9,
        )
        result = self.engine.record_affective_observation(signals)
        self.assertIsNone(result["assessment"]["strain_index"])
        self.assertIsNone(self.engine.affective_history()[0]["strain_index"])
        self.assertIn("strain_unobserved", result["meta_reflection"]["explanation"])

    def test_second_observation_compares_with_previous_source_state(self):
        self.engine.record_affective_observation(
            self.signals(quality=0.5, errors=0.3), source="software_adapter"
        )
        result = self.engine.record_affective_observation(
            self.signals(quality=0.95), source="software_adapter"
        )
        self.assertEqual(result["meta_reflection"]["trend"], "improving")
        self.assertGreater(result["meta_reflection"]["positive_delta"], 0)
        self.assertEqual(
            self.engine.affective_history(source="software_adapter")[0]["trend"],
            "improving",
        )

    def test_sources_have_independent_temporal_histories(self):
        self.engine.record_affective_observation(
            self.signals(quality=0.4), source="hardware_adapter"
        )
        result = self.engine.record_affective_observation(
            self.signals(quality=0.95), source="software_adapter"
        )
        self.assertEqual(result["meta_reflection"]["trend"], "initial")

    def test_critical_safety_or_integrity_state_is_not_downgraded(self):
        result = self.engine.record_affective_observation(
            self.signals(quality=0.95, data_loss=0.5)
        )
        self.assertEqual(result["assessment"]["recommendation"], "abstain")
        self.assertEqual(
            result["meta_reflection"]["recommended_attention"], "abstain"
        )

    def test_reopens_database_and_retains_only_functional_metadata(self):
        self.engine.record_affective_observation(self.signals())
        reopened = CEUNIAEngine(self.db)
        history = reopened.affective_history()
        self.assertEqual(len(history), 1)
        self.assertNotIn("raw_payload", history[0])
        self.assertNotIn("prompt", str(history[0]).casefold())
        self.assertEqual(
            reopened.affective_metrics()["raw_payloads_persisted"], False
        )

    def test_metrics_summarize_temporal_trends(self):
        self.engine.record_affective_observation(
            self.signals(quality=0.5, errors=0.3)
        )
        self.engine.record_affective_observation(self.signals(quality=0.95))
        metrics = self.engine.affective_metrics()
        self.assertEqual(metrics["total_observations"], 2)
        self.assertEqual(metrics["improving"], 1)
        self.assertEqual(metrics["degrading"], 0)

    def test_rejects_unknown_source_and_invalid_payload(self):
        with self.assertRaises(ValueError):
            self.engine.record_affective_observation(
                self.signals(), source="untrusted_device_123"
            )
        with self.assertRaises(TypeError):
            self.engine.record_affective_observation({"task_success": 1.0})

    def test_history_bounds_are_validated(self):
        with self.assertRaises(ValueError):
            self.engine.affective_history(0)
        with self.assertRaises(ValueError):
            self.engine.affective_history(1, source="unknown")

    def test_legacy_affective_rows_migrate_with_unknown_strain_coverage(self):
        legacy_db = os.path.join(self.temp.name, "legacy.sqlite3")
        with sqlite3.connect(legacy_db) as db:
            db.execute("""
                CREATE TABLE affective_observations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    observed_at TEXT NOT NULL,
                    positive_index REAL NOT NULL,
                    strain_index REAL NOT NULL,
                    confidence_index REAL NOT NULL,
                    labels_json TEXT NOT NULL,
                    recommendation TEXT NOT NULL,
                    reasons_json TEXT NOT NULL,
                    trend TEXT NOT NULL,
                    reflection_json TEXT NOT NULL
                )
            """)
            db.execute("""
                INSERT INTO affective_observations
                (source, observed_at, positive_index, strain_index,
                 confidence_index, labels_json, recommendation,
                 reasons_json, trend, reflection_json)
                VALUES ('runtime', '2026-01-01T00:00:00+00:00', 0.8, 0.0,
                        0.8, '[]', 'continue', '[]', 'stable', '{}')
            """)
        migrated = CEUNIAEngine(legacy_db)
        self.assertIsNone(migrated.affective_history()[0]["strain_index"])
        next_state = migrated.record_affective_observation(
            OperationalSignals(
                task_success=0.95, coherence=0.95, evidence_quality=0.95,
                safety_compliance=1.0, stability=0.95,
            )
        )
        self.assertEqual(
            next_state["meta_reflection"]["trend"],
            "quality_improving_strain_unknown",
        )

    def test_runtime_metrics_expose_affective_memory_summary(self):
        metrics = self.engine.metrics()
        self.assertEqual(metrics["affective_memory"]["total_observations"], 0)
        self.assertFalse(metrics["affective_memory"]["raw_payloads_persisted"])


if __name__ == "__main__":
    unittest.main()
