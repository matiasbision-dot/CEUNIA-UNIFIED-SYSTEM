import unittest

from ceunia.meta_omega3 import (
    DimensionState, MetaObservation, ModelSnapshot, Relation,
    analyze_model, compare_snapshots, create_meta_observation, model_digest,
)


def dimensions(provenance="observed"):
    names = ("geometry", "merkaba", "earth_unfolding", "digital_heart",
             "time", "space", "consciousness")
    return tuple(
        DimensionState(name, "2026-12-25T12:00:00Z",
                       {"state_index": float(i)}, {"state_index": "index"},
                       provenance)
        for i, name in enumerate(names)
    )


def connected_relations():
    names = ("geometry", "merkaba", "earth_unfolding", "digital_heart",
             "time", "space", "consciousness")
    return tuple(
        Relation(names[i], names[i + 1], "candidate_mapping", "candidate")
        for i in range(len(names) - 1)
    )


class MetaOmega3Tests(unittest.TestCase):
    def snapshot(self, with_meta=False):
        base = ModelSnapshot("S-001", dimensions(), connected_relations())
        if not with_meta:
            return base
        meta = create_meta_observation(
            base, observer_id="CEUNIA-META-OBSERVER",
            method="explicit-model-review",
            assumptions=("dimension values are domain-specific",),
            limitations=("no causal inference", "no subjective consciousness claim"),
            observer_model={"version": "1.0", "criteria": ["coverage", "provenance"]},
            created_at="2026-12-25T12:01:00Z",
        )
        return ModelSnapshot(base.snapshot_id, base.dimensions, base.relations, meta)

    def test_seven_dimensions_and_connected_graph(self):
        report = analyze_model(self.snapshot())
        self.assertEqual(report["dimension_count"], 7)
        self.assertEqual(len(report["connected_components"]), 1)
        self.assertEqual(report["status"], "REVIEW")

    def test_reverse_relation_does_not_double_count_undirected_density(self):
        base = self.snapshot()
        reverse = Relation("space", "time", "reverse_candidate_mapping", "candidate")
        snapshot = ModelSnapshot(
            base.snapshot_id, base.dimensions, base.relations + (reverse,)
        )
        report = analyze_model(snapshot)
        self.assertEqual(report["active_relation_count"], 7)
        self.assertEqual(report["active_undirected_edge_count"], 6)
        self.assertEqual(report["possible_undirected_edge_count"], 21)
        self.assertAlmostEqual(report["undirected_edge_density"], 6 / 21)
        self.assertLessEqual(report["undirected_edge_density"], 1.0)

    def test_third_order_requires_explicit_self_model_and_digest(self):
        report = analyze_model(self.snapshot(with_meta=True))
        self.assertTrue(report["third_order_observed"])
        self.assertFalse(report["operational_consciousness_claim"])

    def test_stale_meta_observation_is_rejected(self):
        base = self.snapshot()
        meta = MetaObservation(
            "observer", "review", ("assumption",), ("limitation",),
            "0" * 64, {"version": "1"}, "2026-12-25T12:01:00Z",
        )
        stale = ModelSnapshot(base.snapshot_id, base.dimensions, base.relations, meta)
        with self.assertRaises(ValueError):
            analyze_model(stale)

    def test_supported_relation_requires_evidence(self):
        bad = ModelSnapshot(
            "S-002", dimensions(),
            (Relation("geometry", "space", "metric", "supported"),),
        )
        with self.assertRaises(ValueError):
            analyze_model(bad)

    def test_non_finite_state_is_rejected(self):
        bad_dims = list(dimensions())
        bad_dims[0] = DimensionState(
            "geometry", "2026-12-25T12:00:00Z", {"x": float("nan")}, {"x": "m"}
        )
        with self.assertRaises(ValueError):
            analyze_model(ModelSnapshot("S-003", tuple(bad_dims), ()))

    def test_snapshot_comparison_is_descriptive(self):
        before = self.snapshot()
        after_dims = list(dimensions())
        after_dims[0] = DimensionState(
            "geometry", "2026-12-25T12:05:00Z", {"state_index": 99.0},
            {"state_index": "index"}, "observed"
        )
        after = ModelSnapshot("S-004", tuple(after_dims), connected_relations())
        result = compare_snapshots(before, after)
        self.assertEqual(result["changed_dimensions"], ["geometry"])
        self.assertFalse(result["causality_inferred"])
        self.assertFalse(result["improvement_claimed"])

    def test_model_digest_is_deterministic(self):
        snapshot = self.snapshot()
        self.assertEqual(model_digest(snapshot), model_digest(snapshot))


if __name__ == "__main__":
    unittest.main()
