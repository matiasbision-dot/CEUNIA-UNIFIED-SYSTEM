import unittest

from ceunia.guardian_compare import ComparisonError, compare_concepts


class GuardianCompareTests(unittest.TestCase):
    def concept(self, **changes):
        value = {
            "concept_id": "concept-a",
            "label": "Punto Albedrío",
            "definition": "Evaluar alternativas antes de intervenir y medir consecuencias.",
            "relations": ["observación simulación decisión aprendizaje"],
            "architectural_role": "control transversal de decisiones",
            "dependencies": ["memoria viva metaobservador"],
            "version": "1.0",
        }
        value.update(changes)
        return value

    def test_related_concepts_return_explainable_candidate(self):
        left = self.concept()
        right = self.concept(
            concept_id="concept-b",
            label="Albedrío decisional",
            definition="Comparar alternativas antes de actuar y evaluar resultados.",
            relations=["observación simulación decisión aprendizaje"],
        )
        result = compare_concepts(left, right)
        self.assertEqual(result["status"], "CANDIDATE_FOR_REVIEW")
        self.assertIsNotNone(result["heuristic_score"])
        self.assertTrue(result["matched_terms"])
        self.assertTrue(result["alternative_explanations_required"])

    def test_unrelated_concepts_are_not_forced_into_a_match(self):
        left = self.concept()
        right = self.concept(
            concept_id="concept-c", label="Oceanografía",
            definition="Estudio de corrientes marinas, salinidad y mareas.",
            relations=["sedimentos plancton arrecifes"],
            architectural_role="medición de ecosistemas costeros",
            dependencies=["boyas sensores mareógrafos"],
        )
        result = compare_concepts(left, right)
        self.assertEqual(result["status"], "INSUFFICIENT_EVIDENCE")
        self.assertIsNone(result["heuristic_score"])

    def test_shared_generic_word_is_insufficient(self):
        left = self.concept(label="Sistema", definition="Sistema", relations=[],
                            architectural_role="Sistema", dependencies=[])
        right = self.concept(concept_id="concept-d", label="Sistema",
                             definition="Sistema", relations=[],
                             architectural_role="Sistema", dependencies=[])
        result = compare_concepts(left, right)
        self.assertEqual(result["status"], "INSUFFICIENT_EVIDENCE")

    def test_generic_shared_vocabulary_does_not_satisfy_evidence_gate(self):
        left = self.concept(
            label="Sistema de datos",
            definition="Modelo general para organizar datos y procesos.",
            relations=["datos procesos modelos"],
            architectural_role="gestión de información",
            dependencies=["sistema información"],
        )
        right = self.concept(
            concept_id="concept-g",
            label="Sistema de modelos",
            definition="Estructura general para organizar modelos y datos.",
            relations=["modelos procesos datos"],
            architectural_role="gestión de información",
            dependencies=["sistema información"],
        )
        result = compare_concepts(left, right)
        self.assertEqual(result["status"], "INSUFFICIENT_EVIDENCE")
        self.assertGreater(result["raw_similarity_score"], 0.3)
        self.assertEqual(result["evidence_token_count"], 0)

    def test_low_similarity_abstains_even_with_shared_terms(self):
        left = self.concept(
            label="Sistema de análisis",
            definition="Comparar riesgos y alternativas para decidir.",
            relations=["riesgos alternativas decisión"],
            architectural_role="evaluación previa",
            dependencies=["historial contexto"],
        )
        right = self.concept(
            concept_id="concept-h",
            label="Sistema de sensores",
            definition="Medir temperatura y presión con equipos locales.",
            relations=["temperatura presión medición"],
            architectural_role="monitoreo ambiental",
            dependencies=["historial sensores"],
        )
        result = compare_concepts(left, right)
        self.assertEqual(result["status"], "INSUFFICIENT_EVIDENCE")

    def test_same_id_rejected(self):
        with self.assertRaises(ComparisonError):
            compare_concepts(self.concept(), self.concept())

    def test_missing_required_field_rejected(self):
        bad = self.concept()
        bad["definition"] = ""
        with self.assertRaises(ComparisonError):
            compare_concepts(bad, self.concept(concept_id="concept-e"))

    def test_invalid_relations_rejected(self):
        bad = self.concept(relations="not-a-list")
        with self.assertRaises(ComparisonError):
            compare_concepts(bad, self.concept(concept_id="concept-f"))


if __name__ == "__main__":
    unittest.main()
