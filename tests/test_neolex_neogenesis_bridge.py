import json
import unittest

from ceunia.neolex import propose_candidate
from ceunia.neogenesis_runtime import EvidenceLevel, NeogenesisRuntime
from ceunia.neolex_neogenesis import record_lexical_candidate


class NeolexNeogenesisBridgeTests(unittest.TestCase):
    def candidate(self, definition="Generación de conocimiento léxico nuevo"):
        return propose_candidate(
            term="Neoglosia",
            definition=definition,
            formation="neo- + -glosia",
            context="CEUNIA METALEXICON Ω",
            related_terms=("neogénesis", "metasemántica"),
            possibilities=("crear vocablos", "explorar significados"),
            created_at_utc="2026-12-30T12:00:00Z",
        )

    def test_candidate_is_recorded_as_hypothesis_without_adoption(self):
        runtime = NeogenesisRuntime()
        result = record_lexical_candidate(
            runtime, self.candidate(),
            occurred_at_utc="2026-12-30T12:01:00Z",
            source_reference="experiment:metalexicon-ev7",
            declared_author="Néstor Matías de la Peña",
        )
        self.assertFalse(result.already_recorded)
        self.assertEqual(len(runtime.events), 1)
        event = runtime.events[0]
        self.assertEqual(event.kind, "hypothesis")
        self.assertEqual(event.evidence_level, EvidenceLevel.UNKNOWN.value)
        payload = json.loads(event.content)
        self.assertEqual(payload["schema"], "CEUNIA_NEOLEX_NEOGENESIS_BRIDGE_V1")
        self.assertEqual(payload["candidate"]["term"], "Neoglosia")
        self.assertEqual(payload["declared_author"], "Néstor Matías de la Peña")
        self.assertEqual(payload["adoption_status"], "not_adopted")
        self.assertEqual(payload["authorization_status"], "not_granted")
        self.assertEqual(payload["execution_status"], "not_executed")
        self.assertIn(self.candidate().record_sha256, event.evidence_refs[0])

    def test_replay_of_same_candidate_is_idempotent(self):
        runtime = NeogenesisRuntime()
        candidate = self.candidate()
        first = record_lexical_candidate(
            runtime, candidate, occurred_at_utc="2026-12-30T12:01:00Z"
        )
        second = record_lexical_candidate(
            runtime, candidate, occurred_at_utc="2026-12-30T12:02:00Z"
        )
        self.assertFalse(first.already_recorded)
        self.assertTrue(second.already_recorded)
        self.assertEqual(first.event.digest, second.event.digest)
        self.assertEqual(len(runtime.events), 1)

    def test_changed_candidate_record_creates_distinct_hypothesis(self):
        runtime = NeogenesisRuntime()
        first = self.candidate()
        revised = self.candidate("Generación y revisión de conocimiento léxico")
        record_lexical_candidate(runtime, first, occurred_at_utc="2026-12-30T12:01:00Z")
        record_lexical_candidate(runtime, revised, occurred_at_utc="2026-12-30T12:02:00Z")
        self.assertEqual(len(runtime.events), 2)
        self.assertNotEqual(runtime.events[0].event_id, runtime.events[1].event_id)

    def test_invalid_inputs_and_timezone_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "runtime_must_be_NeogenesisRuntime"):
            record_lexical_candidate(object(), self.candidate())
        with self.assertRaisesRegex(ValueError, "candidate_must_be_LexicalCandidate"):
            record_lexical_candidate(NeogenesisRuntime(), object())
        with self.assertRaisesRegex(ValueError, "include_timezone"):
            record_lexical_candidate(
                NeogenesisRuntime(), self.candidate(),
                occurred_at_utc="2026-12-30T12:01:00",
            )
        with self.assertRaisesRegex(ValueError, "declared_author"):
            record_lexical_candidate(
                NeogenesisRuntime(), self.candidate(), declared_author=" "
            )


if __name__ == "__main__":
    unittest.main()
