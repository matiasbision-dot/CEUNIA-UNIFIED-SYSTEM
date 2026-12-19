import unittest

from ceunia.neolex import (
    SCHEMA_VERSION,
    candidate_to_dict,
    detect_lexical_gaps,
    evaluate_generativity,
    normalize_term,
    propose_candidate,
)


class NeolexOmegaTests(unittest.TestCase):
    def test_schema_and_unicode_normalization(self):
        self.assertEqual(SCHEMA_VERSION, "NEOLEX-OMEGA-0.2")
        self.assertEqual(normalize_term("  NEOGÉNESIS  "), "neogénesis")
        self.assertEqual(normalize_term("memoria   viva"), "memoria viva")

    def test_detects_only_local_exact_match_gaps(self):
        observations = [
            {"phenomenon_id": "p1", "description": "Proceso conocido",
             "context": "ciencia", "labels": ["memoria viva"]},
            {"phenomenon_id": "p2", "description": "Relación emergente",
             "context": "lenguaje", "labels": ["relación sin nombre"]},
        ]
        result = detect_lexical_gaps(observations, ["Memoria Viva"])
        self.assertEqual(result[0].gap_status, "label_found_in_local_lexicon")
        self.assertEqual(result[1].gap_status, "potential_local_lexical_gap")
        self.assertEqual(len(result[1].gap_hash), 64)

    def test_null_and_non_string_observation_fields_rejected(self):
        for observation in (
            {"phenomenon_id": None, "description": "x"},
            {"phenomenon_id": "x", "description": None},
            {"phenomenon_id": "x", "description": "x", "context": None},
            {"phenomenon_id": "x", "description": "x", "labels": "not-a-list"},
        ):
            with self.subTest(observation=observation):
                with self.assertRaises(ValueError):
                    detect_lexical_gaps([observation], [])

    def test_known_terms_must_be_a_sequence_of_strings(self):
        with self.assertRaises(ValueError):
            detect_lexical_gaps([], "single string is not a lexicon")
        with self.assertRaises(ValueError):
            propose_candidate(
                term="x", definition="x", formation="x", context="x",
                known_terms="single string is not a lexicon",
            )

    def test_unhashable_candidate_status_rejected_cleanly(self):
        with self.assertRaises(ValueError):
            propose_candidate(
                term="x", definition="x", formation="x", context="x",
                status=[],
            )

    def test_duplicate_phenomenon_ids_rejected(self):
        repeated = [
            {"phenomenon_id": "x", "description": "a", "labels": []},
            {"phenomenon_id": "x", "description": "b", "labels": []},
        ]
        with self.assertRaises(ValueError):
            detect_lexical_gaps(repeated, [])

    def test_local_absence_is_not_claimed_as_historical_novelty(self):
        candidate = propose_candidate(
            term="Neolexia", definition="Exploración y generación léxica",
            formation="neo- + lexía", context="CEUNIA",
            created_at_utc="2026-12-19T00:00:00Z",
        )
        self.assertEqual(candidate.novelty_status, "not_found_in_supplied_local_lexicon")
        self.assertEqual(candidate.status, "experimental")

    def test_known_local_term_is_detected(self):
        candidate = propose_candidate(
            term="Neogénesis", definition="Proceso de formación de algo nuevo",
            formation="neo- + génesis", context="CEUNIA",
            known_terms=["NEOGÉNESIS"],
            created_at_utc="2026-12-19T00:00:00Z",
        )
        self.assertEqual(candidate.novelty_status, "present_in_supplied_local_lexicon")

    def test_candidate_identity_is_stable_but_full_record_hash_tracks_status(self):
        common = dict(
            term="Potercia", definition="Potencia e inercia",
            formation="fusión léxica", context="CEUNIA",
            created_at_utc="2026-12-19T00:00:00Z",
        )
        experimental = propose_candidate(**common)
        documented = propose_candidate(
            **common,
            status="documented_usage",
            status_evidence={
                "source": "https://example.org/usage",
                "reviewer": "reviewer-id",
                "reviewed_at_utc": "2026-12-19T01:00:00Z",
                "reference": "evidence-001",
            },
        )
        self.assertEqual(experimental.candidate_id, documented.candidate_id)
        self.assertNotEqual(experimental.record_sha256, documented.record_sha256)

    def test_non_experimental_status_requires_evidence(self):
        with self.assertRaises(ValueError):
            propose_candidate(
                term="Neolexia", definition="x", formation="x",
                context="CEUNIA", status="accepted_external",
            )

    def test_invalid_status_and_evidence_rejected(self):
        with self.assertRaises(ValueError):
            propose_candidate(
                term="x", definition="x", formation="x", context="x",
                status="accepted_by_dictionary",
            )
        with self.assertRaises(ValueError):
            propose_candidate(
                term="x", definition="x", formation="x", context="x",
                status="under_review",
                status_evidence={"source": "x"},
            )

    def test_json_ready_record_contains_evidence_and_full_hash(self):
        candidate = propose_candidate(
            term="Neolexia", definition="Exploración léxica",
            formation="neo + lexía", context="CEUNIA",
            created_at_utc="2026-12-19T00:00:00Z",
        )
        payload = candidate_to_dict(candidate)
        self.assertIsInstance(payload["related_terms"], list)
        self.assertIsNone(payload["status_evidence"])
        self.assertEqual(len(payload["record_sha256"]), 64)

    def test_generativity_is_descriptive_not_a_validity_score(self):
        candidate = propose_candidate(
            term="Neolexia", definition="Motor de descubrimiento léxico",
            formation="neo + lexía", context="CEUNIA",
            possibilities=["nuevas preguntas", "nuevos conceptos"],
            created_at_utc="2026-12-19T00:00:00Z",
        )
        metrics = evaluate_generativity(candidate)
        self.assertEqual(metrics["declared_possibility_count"], 2)
        self.assertIn("require separate studies", metrics["interpretation"])


if __name__ == "__main__":
    unittest.main()
