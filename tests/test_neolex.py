import unittest

from ceunia.neolex import (
    detect_lexical_gaps, evaluate_generativity, normalize_term,
    propose_candidate,
)


class NeolexOmegaTests(unittest.TestCase):
    def test_normalization_is_case_and_unicode_stable(self):
        self.assertEqual(normalize_term("  NEOGÉNESIS  "), "neogénesis")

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

    def test_local_absence_is_not_claimed_as_historical_novelty(self):
        candidate = propose_candidate(
            term="Neolexia", definition="Exploración y generación léxica",
            formation="neo- + lexía", context="CEUNIA",
        )
        self.assertEqual(candidate.novelty_status, "not_found_in_supplied_local_lexicon")
        self.assertEqual(candidate.status, "experimental")

    def test_known_local_term_is_detected(self):
        candidate = propose_candidate(
            term="Neogénesis", definition="Proceso de formación de algo nuevo",
            formation="neo- + génesis", context="CEUNIA",
            known_terms=["NEOGÉNESIS"],
        )
        self.assertEqual(candidate.novelty_status, "present_in_supplied_local_lexicon")

    def test_candidate_identity_and_hash_are_deterministic(self):
        args = dict(term="Potercia", definition="Potencia e inercia",
                    formation="fusión léxica", context="CEUNIA")
        first, second = propose_candidate(**args), propose_candidate(**args)
        self.assertEqual(first.candidate_id, second.candidate_id)
        self.assertEqual(first.record_sha256, second.record_sha256)

    def test_possibilities_are_counted_without_claiming_validation(self):
        candidate = propose_candidate(
            term="Neolexia", definition="Motor de descubrimiento léxico",
            formation="neo + lexía", context="CEUNIA",
            possibilities=["nuevas preguntas", "nuevos conceptos"],
        )
        metrics = evaluate_generativity(candidate)
        self.assertEqual(metrics["declared_possibility_count"], 2)
        self.assertIn("require separate studies", metrics["interpretation"])

    def test_invalid_observation_and_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            detect_lexical_gaps([{"phenomenon_id": "x"}], [])
        repeated = [
            {"phenomenon_id": "x", "description": "a", "labels": []},
            {"phenomenon_id": "x", "description": "b", "labels": []},
        ]
        with self.assertRaises(ValueError):
            detect_lexical_gaps(repeated, [])

    def test_invalid_candidate_rejected(self):
        with self.assertRaises(ValueError):
            propose_candidate(term=" ", definition="x", formation="x", context="x")
        with self.assertRaises(ValueError):
            propose_candidate(term="x", definition="x", formation="x",
                              context="x", status="accepted_by_dictionary")


if __name__ == "__main__":
    unittest.main()
