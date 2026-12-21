import unittest

from ceunia.integration.idea_engine_graph_adapter import GRAPH_SCHEMA
from ceunia.integration.temporal_opportunity_cycle import build_temporal_opportunity_cycle


SOURCE_COMMIT = "8efd55edce760a481bbdf32975c3dae05f49289b"


def fixture_graph():
    return {
        "schema_version": GRAPH_SCHEMA,
        "graph_id": "ceunia-temporal-test",
        "updated_at": "2026-12-20T00:00:00Z",
        "nodes": [
            {"id": "a", "type": "idea", "domain": "ideas", "title": "Metaobservación",
             "tags": ["meta", "observación"], "status": "candidate",
             "evidence_level": "documented", "source_refs": ["docs/meta.md"]},
            {"id": "b", "type": "technology", "domain": "technology", "title": "Memoria",
             "tags": ["meta", "memoria"], "status": "implemented",
             "evidence_level": "reproducible", "source_refs": ["docs/memory.md"]},
            {"id": "c", "type": "research", "domain": "mathematics", "title": "Geometría",
             "tags": ["pi", "phi"], "status": "proposed",
             "evidence_level": "unknown", "source_refs": []},
        ],
        "edges": [],
    }


class TemporalOpportunityCycleTests(unittest.TestCase):
    def test_builds_past_present_future_without_mutating_snapshot(self):
        graph = fixture_graph()
        before = repr(graph)
        report = build_temporal_opportunity_cycle(
            graph, source_commit=SOURCE_COMMIT,
            observed_at_utc="2026-12-20T01:00:00-03:00", top_k=10,
        )
        self.assertEqual(repr(graph), before)
        self.assertEqual(report["past"]["source_updated_at_utc"], "2026-12-20T00:00:00Z")
        self.assertEqual(report["present"]["observed_at_utc"], "2026-12-20T04:00:00Z")
        self.assertTrue(report["future"])
        self.assertTrue(all(p["status"] == "proposed" for p in report["future"]))
        self.assertTrue(all(p["point_albedrio"] == "REVIEW_REQUIRED" for p in report["future"]))
        self.assertTrue(all(p["execution_authorized"] is False for p in report["future"]))
        self.assertFalse(report["governance"]["graph_mutated"])
        self.assertFalse(report["governance"]["proposals_promoted"])

    def test_same_snapshot_and_observation_are_reproducible(self):
        args = dict(source_commit=SOURCE_COMMIT, observed_at_utc="2026-12-20T04:00:00Z")
        first = build_temporal_opportunity_cycle(fixture_graph(), **args)
        second = build_temporal_opportunity_cycle(fixture_graph(), **args)
        self.assertEqual(first["cycle_id"], second["cycle_id"])
        self.assertEqual(first["cycle_sha256"], second["cycle_sha256"])

    def test_rejects_future_snapshot_and_naive_time(self):
        graph = fixture_graph()
        with self.assertRaisesRegex(ValueError, "newer_than_observation"):
            build_temporal_opportunity_cycle(
                graph, source_commit=SOURCE_COMMIT, observed_at_utc="2026-12-19T00:00:00Z"
            )
        with self.assertRaisesRegex(ValueError, "include_timezone"):
            build_temporal_opportunity_cycle(
                graph, source_commit=SOURCE_COMMIT, observed_at_utc="2026-12-21T00:00:00"
            )

    def test_rejects_invalid_commit(self):
        with self.assertRaisesRegex(ValueError, "full_git_sha"):
            build_temporal_opportunity_cycle(
                fixture_graph(), source_commit="main", observed_at_utc="2026-12-20T04:00:00Z"
            )


if __name__ == "__main__":
    unittest.main()
