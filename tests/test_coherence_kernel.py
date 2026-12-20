import unittest
from core.coherence_kernel import assess_coherence

def sample():
    return {
        "assessment_id":"A-001","scope":"Proceso de atención","method_id":"CEUNIA-COHERENCE",
        "method_version":"1.0.0","reviewer_id":"reviewer-human-1","created_at":"2026-12-20T15:00:00-03:00",
        "criteria":[{"criterion_id":"C1","description":"La entrada tiene responsable.","required":True},
                    {"criterion_id":"C2","description":"La salida tiene evidencia.","required":True}],
        "claims":[{"claim_id":"CL1","criterion_id":"C1","claim_type":"observation","text":"Hay responsable.","evidence_refs":["DOC-1#p2"]},
                  {"claim_id":"CL2","criterion_id":"C2","claim_type":"inference","text":"Falta registro.","evidence_refs":["DOC-2#p4"]}],
        "relations":[{"from_claim":"CL1","to_claim":"CL2","relation_type":"depends_on"}],
        "perspectives":[{"actor_id":"human","position":"Proceso suficientemente documentado."},
                        {"actor_id":"assistant","position":"Falta evidencia de cierre."}],
    }

class CoherenceKernelTests(unittest.TestCase):
    def test_three_dimensions_and_divergence_are_preserved(self):
        result=assess_coherence(sample())
        self.assertEqual(result["status"],"REVIEW_REQUIRED")
        self.assertEqual(result["perspective_status"],"DIVERGENT_PERSPECTIVES")
        self.assertEqual(set(result["dimensions"]),{"coherence","meta_coherence","co_herencia"})
        self.assertIn("PERSPECTIVES_REMAIN_DIVERGENT",{x["code"] for x in result["findings"]})

    def test_missing_evidence_and_criterion_coverage(self):
        data=sample(); data["claims"][1]["evidence_refs"]=[]; data["claims"][1]["criterion_id"]="C1"
        codes={x["code"] for x in assess_coherence(data)["findings"]}
        self.assertIn("UNSUPPORTED_CLAIM",codes)
        self.assertIn("REQUIRED_CRITERION_UNCOVERED",codes)

    def test_contradictions_are_flagged_not_auto_resolved(self):
        data=sample(); data["relations"].append({"from_claim":"CL1","to_claim":"CL2","relation_type":"contradicts"})
        result=assess_coherence(data)
        self.assertEqual(result["dimensions"]["coherence"]["contradiction_pairs"],[["CL1","CL2"]])
        self.assertIn("CONTRADICTION_REQUIRES_REVIEW",{x["code"] for x in result["findings"]})

    def test_aligned_views_do_not_claim_truth(self):
        data=sample(); data["perspectives"][1]["position"]=data["perspectives"][0]["position"]
        result=assess_coherence(data)
        self.assertEqual(result["perspective_status"],"MULTI_PERSPECTIVE_ALIGNED")
        self.assertEqual(result["status"],"STRUCTURALLY_COHERENT")

    def test_duplicate_claim_ids_fail_closed(self):
        data=sample(); data["claims"].append(dict(data["claims"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate_claim_id"): assess_coherence(data)

    def test_missing_method_version_is_rejected(self):
        data=sample(); data["method_version"]=""
        with self.assertRaisesRegex(ValueError,"method_version_required"): assess_coherence(data)

if __name__=="__main__": unittest.main()
