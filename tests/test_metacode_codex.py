import unittest
from ceunia.metacode.codex import (
    CodeUnit, CodeRelation, VisualModifiers, assess_claim, translate_code,
    validate_relation_graph,
)


class CodexTests(unittest.TestCase):
    def make_code(self, **kw):
        base = dict(code_id="body-01", code_type="somatic", representation={"signal": "breath"},
                    source="user-described text", evidence_class="subjective_report",
                    claim_domain="subjective", context={"time": "t0"})
        base.update(kw)
        return CodeUnit(**base)

    def test_visual_modifiers_do_not_change_claim(self):
        a = self.make_code(visual=VisualModifiers(size="large", color="blue", shape="circle"))
        b = self.make_code(visual=VisualModifiers(size="small", color="red", shape="square"))
        self.assertNotEqual(a.content_hash, b.content_hash)
        self.assertEqual(assess_claim(a), assess_claim(b))
        self.assertFalse(assess_claim(a)["eligible_as_empirical_input"])

    def test_translation_preserves_lineage_and_evidence(self):
        source = self.make_code()
        target = translate_code(source, new_code_id="meaning-01", target_type="semantic",
                                representation="breath as metaphor", translator="CEUNIA-Codex")
        self.assertEqual(target.parent_code_ids, (source.code_id,))
        self.assertEqual(target.evidence_class, source.evidence_class)
        self.assertEqual(target.metadata["derived_from_hash"], source.content_hash)

    def test_metaphor_never_upgrades_to_empirical(self):
        code = self.make_code(evidence_class="metaphor", claim_domain="metaphorical")
        result = assess_claim(code)
        self.assertEqual(result["status"], "METAPHOR_ONLY")
        self.assertFalse(result["truth_validated"])

    def test_instrument_measurement_is_not_auto_validated(self):
        code = self.make_code(evidence_class="instrument_measurement", claim_domain="empirical")
        result = assess_claim(code)
        self.assertTrue(result["eligible_as_empirical_input"])
        self.assertFalse(result["truth_validated"])

    def test_relation_graph_checks_references_and_hash(self):
        a = self.make_code()
        b = translate_code(a, new_code_id="semantic-01", target_type="semantic",
                           representation="translated", translator="test")
        result = validate_relation_graph([a, b], [CodeRelation(a.code_id, b.code_id, "translates")])
        self.assertTrue(result["valid"])
        self.assertTrue(result["identity_preserved"])
        self.assertEqual(len(result["graph_sha256"]), 64)

    def test_unknown_relation_endpoint_fails_closed(self):
        a = self.make_code()
        with self.assertRaisesRegex(ValueError, "unknown_code"):
            validate_relation_graph([a], [CodeRelation(a.code_id, "missing", "supports")])

    def test_nonfinite_representation_is_rejected(self):
        with self.assertRaises(ValueError):
            self.make_code(representation={"measurement": float("nan")})

    def test_invalid_self_parent_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "own_parent"):
            self.make_code(parent_code_ids=("body-01",))


if __name__ == "__main__":
    unittest.main()
