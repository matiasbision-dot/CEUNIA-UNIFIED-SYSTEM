import unittest

from ceunia.integration.idea_engine_graph_adapter import (
    GRAPH_SCHEMA,
    build_proposal_event,
    compare_rankings,
    generate_proposals,
    validate_graph_event,
)


SOURCE_COMMIT = "a" * 40


def fixture_graph():
    return {
        "schema_version": GRAPH_SCHEMA,
        "graph_id": "ceunia-test",
        "nodes": [
            {"id": "idea-a", "type": "idea", "domain": "ideas", "title": "Metaobservación",
             "tags": ["meta", "observacion", "aprendizaje"], "status": "candidate",
             "evidence_level": "documented", "source_refs": ["docs/meta.md"]},
            {"id": "idea-b", "type": "technology", "domain": "technology", "title": "Memoria verificable",
             "tags": ["meta", "memoria", "aprendizaje"], "status": "implemented",
             "evidence_level": "reproducible", "source_refs": ["docs/memory.md"]},
            {"id": "idea-c", "type": "research", "domain": "mathematics", "title": "Geometría",
             "tags": ["pi", "phi", "geometria"], "status": "candidate",
             "evidence_level": "unknown", "source_refs": []},
            {"id": "domain-ideas", "type": "domain", "domain": "ideas", "title": "Ideas",
             "tags": ["ideas"], "status": "candidate", "evidence_level": "unknown", "source_refs": []},
        ],
        "edges": [],
    }


class IdeaEngineGraphAdapterTests(unittest.TestCase):
    def test_proposals_are_deterministic_and_do_not_mutate_graph(self):
        graph = fixture_graph()
        before = repr(graph)
        first = generate_proposals(graph, top_k=10)
        second = generate_proposals(graph, top_k=10)
        self.assertEqual([p.to_dict() for p in first], [p.to_dict() for p in second])
        self.assertEqual(repr(graph), before)
        self.assertTrue(all(p.status == "proposed" for p in first))
        self.assertTrue(all(p.point_albedrio == "REVIEW_REQUIRED" for p in first))

    def test_meta_ranker_and_jaccard_baseline_are_compared(self):
        graph = fixture_graph()
        proposals = generate_proposals(graph, top_k=10)
        report = compare_rankings(
            proposals,
            expected_pairs={("idea-a", "idea-b"), ("idea-b", "idea-c")},
            k=2,
        )
        self.assertEqual(report["candidate_count"], 3)
        self.assertEqual(report["baseline_method"], "tag_jaccard_only")
        self.assertEqual(report["meta_method"], "weighted_affinity_complementarity_evidence_novelty_domain")
        self.assertGreaterEqual(report["meta_precision_at_k"], 0.0)
        self.assertLessEqual(report["meta_precision_at_k"], 1.0)
        self.assertGreater(report["meta_precision_at_k"], report["baseline_precision_at_k"])
        self.assertEqual(report["baseline_precision_at_k"], 0.5)
        self.assertEqual(report["meta_precision_at_k"], 1.0)

    def test_typed_event_preserves_node_and_cer_references_without_promotion(self):
        graph = fixture_graph()
        proposal = generate_proposals(graph, top_k=10)[0]
        event = build_proposal_event(
            graph, proposal, source_commit=SOURCE_COMMIT, cer_event_id="cer-001"
        )
        event_dict = event.to_dict()
        self.assertTrue(validate_graph_event(event_dict, graph))
        self.assertEqual(event_dict["edge_ids"], ())
        self.assertFalse(event_dict["payload"]["execution_authorized"])
        self.assertEqual(event_dict["payload"]["promotion"], "NOT_APPLIED")
        self.assertTrue(event_dict["payload"]["requires_human_review"])

    def test_event_rejects_unknown_node_and_tampering(self):
        graph = fixture_graph()
        proposal = generate_proposals(graph, top_k=10)[0]
        event = build_proposal_event(graph, proposal, source_commit=SOURCE_COMMIT)
        tampered = event.to_dict()
        tampered["payload"]["promotion"] = "ACCEPTED"
        self.assertFalse(validate_graph_event(tampered, graph))

    def test_existing_relationships_are_not_duplicated(self):
        graph = fixture_graph()
        graph["edges"].append({
            "id": "edge-1", "source": "idea-a", "target": "idea-b",
            "type": "supports", "weight": 0.8, "status": "accepted"
        })
        proposals = generate_proposals(graph, top_k=10)
        self.assertFalse(any(
            {p.source_node_id, p.target_node_id} == {"idea-a", "idea-b"}
            for p in proposals
        ))


if __name__ == "__main__":
    unittest.main()
