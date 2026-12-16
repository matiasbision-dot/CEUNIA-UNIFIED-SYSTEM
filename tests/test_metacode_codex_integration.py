import unittest

from ceunia.metacode.codex import (
    CodeUnit, CodeRelation, VisualModifiers, assess_claim, translate_code,
    validate_relation_graph, to_evolution_evidence,
)
from ceunia.metacode.evolution import sha256_json


class CodexIntegrationTests(unittest.TestCase):
    def make_code(self, **overrides):
        data = dict(
            code_id="signal-01", code_type="somatic",
            representation={"signal": "breath"}, source="user-described",
            evidence_class="subjective_report", claim_domain="subjective",
            context={"origin": "test"},
        )
        data.update(overrides)
        return CodeUnit(**data)

    def test_codex_reuses_evolution_hash(self):
        code = self.make_code()
        self.assertEqual(code.content_hash, sha256_json(code.to_dict()))

    def test_visual_metadata_does_not_upgrade_evidence(self):
        a = self.make_code(visual=VisualModifiers(size="large", color="blue"))
        b = self.make_code(visual=VisualModifiers(size="small", color="red"))
        self.assertNotEqual(a.content_hash, b.content_hash)
        self.assertEqual(assess_claim(a)["status"], assess_claim(b)["status"])
        self.assertFalse(assess_claim(a)["truth_validated"])

    def test_translation_preserves_source_identity_and_evidence(self):
        source = self.make_code()
        target = translate_code(
            source, new_code_id="semantic-01", target_type="semantic",
            representation="breath as metaphor", translator="CEUNIA-Codex",
        )
        self.assertEqual(target.parent_code_ids, (source.code_id,))
        self.assertEqual(target.evidence_class, source.evidence_class)
        self.assertEqual(target.metadata["derived_from_hash"], source.content_hash)

    def test_metaphor_cannot_become_empirical(self):
        code = self.make_code(evidence_class="metaphor", claim_domain="metaphorical")
        result = assess_claim(code)
        self.assertEqual(result["status"], "METAPHOR_ONLY")
        self.assertFalse(result["eligible_as_empirical_input"])

    def test_instrument_measurement_is_recorded_not_validated(self):
        code = self.make_code(evidence_class="instrument_measurement", claim_domain="empirical")
        result = assess_claim(code)
        self.assertTrue(result["eligible_as_empirical_input"])
        self.assertFalse(result["truth_validated"])

    def test_graph_integrity_and_evolution_evidence_note(self):
        source = self.make_code()
        derived = translate_code(
            source, new_code_id="semantic-02", target_type="semantic",
            representation="translated", translator="test",
        )
        graph = validate_relation_graph(
            [source, derived], [CodeRelation(source.code_id, derived.code_id, "translates")]
        )
        note = to_evolution_evidence(derived)
        self.assertTrue(graph["valid"])
        self.assertEqual(len(graph["graph_sha256"]), 64)
        self.assertEqual(note["assessment"]["source_code_id"], derived.code_id)
        self.assertEqual(note["note_sha256"], sha256_json({k:v for k,v in note.items() if k != "note_sha256"}))

    def test_unknown_relation_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "unknown_code"):
            validate_relation_graph([self.make_code()], [
                CodeRelation("signal-01", "missing", "supports")
            ])

    def test_nonfinite_values_are_rejected(self):
        with self.assertRaises(ValueError):
            self.make_code(representation={"value": float("nan")})

    def test_invalid_self_parent_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "own_parent"):
            self.make_code(parent_code_ids=("signal-01",))


if __name__ == "__main__":
    unittest.main()
