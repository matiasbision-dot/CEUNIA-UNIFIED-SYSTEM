import unittest
from ceunia.omega19_relational_neogenesis import (
    RelationalEvent, RelationalNeogenesisLedger,
    detect_partial_overlap_candidates
)

def event(i, context, outcome="shared_artifact", participants=("p1", "p2"),
          consented=None, time="2026-12-01T10:00:00+00:00"):
    return RelationalEvent(
        str(i), time, participants, "co_creation", context, outcome,
        "evidence:"+str(i), consented if consented is not None else participants
    )

class Omega19Tests(unittest.TestCase):
    def test_repeated_cross_context_pattern_candidate(self):
        ledger = RelationalNeogenesisLedger()
        ledger.append(event(1, "ctx-a"))
        ledger.append(event(2, "ctx-b", outcome="capability_demonstrated"))
        ledger.append(event(3, "ctx-c"))
        result = ledger.detect_candidates()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].status, "NEOGENESIS_CANDIDATE_REQUIRES_HUMAN_REVIEW")

    def test_single_context_not_candidate(self):
        ledger = RelationalNeogenesisLedger()
        for i in range(3):
            ledger.append(event(i, "same-context"))
        self.assertTrue(ledger.detect_candidates()[0].status.startswith("INSUFFICIENT"))

    def test_all_participants_must_consent(self):
        with self.assertRaises(ValueError):
            event(1, "ctx", consented=("p1",)).validate()

    def test_at_least_two_participants(self):
        with self.assertRaises(ValueError):
            event(1, "ctx", participants=("p1",)).validate()

    def test_timezone_required(self):
        with self.assertRaises(ValueError):
            event(1, "ctx", time="2026-12-01T10:00:00").validate()

    def test_simulated_events_rejected(self):
        e = RelationalEvent("1", "2026-12-01T10:00:00+00:00",
            ("p1", "p2"), "co_creation", "ctx", "shared_artifact",
            "ref", ("p1", "p2"), "simulated")
        with self.assertRaises(ValueError):
            e.validate()

    def test_duplicate_event_rejected(self):
        ledger = RelationalNeogenesisLedger()
        ledger.append(event(1, "ctx-a"))
        with self.assertRaises(ValueError):
            ledger.append(event(1, "ctx-b"))

    def test_inconclusive_outcomes_do_not_trigger_candidate(self):
        ledger = RelationalNeogenesisLedger()
        for i, ctx in enumerate(("a", "b", "c")):
            ledger.append(event(i, ctx, outcome="inconclusive"))
        self.assertTrue(ledger.detect_candidates()[0].status.startswith("INSUFFICIENT"))

    def test_strict_participant_and_threshold_validation(self):
        with self.assertRaises(ValueError):
            event(1, "ctx", participants=("p1", "p1")).validate()
        with self.assertRaises(ValueError):
            event(2, "ctx", participants=("p1", 7)).validate()
        with self.assertRaises(ValueError):
            event(3, "ctx", participants=("p1", "p2"), consented=("p1", "p1")).validate()
        with self.assertRaises(ValueError):
            RelationalNeogenesisLedger().detect_candidates(minimum_events=True)


    def test_partial_overlap_preserves_distinct_participant_sets(self):
        first = event(
            "left", "context-a", participants=("opaque-a", "opaque-b"),
            time="2026-12-01T10:00:00Z"
        )
        second = event(
            "right", "context-b", participants=("opaque-b", "opaque-c"),
            time="2026-12-02T10:00:00+00:00"
        )
        signals = detect_partial_overlap_candidates((first, second))
        self.assertEqual(len(signals), 1)
        signal = signals[0]
        self.assertEqual(signal.shared_participant_count, 1)
        self.assertEqual(signal.left_participant_count, 2)
        self.assertEqual(signal.right_participant_count, 2)
        self.assertEqual(signal.jaccard_overlap, 1 / 3)
        self.assertEqual(signal.context_count, 2)
        self.assertNotIn("opaque-a", repr(signal))
        self.assertNotIn("opaque-b", repr(signal))
        self.assertNotIn("opaque-c", repr(signal))

    def test_partial_overlap_excludes_identical_and_disjoint_sets(self):
        events = (
            event("a", "ctx-a", participants=("p1", "p2")),
            event("b", "ctx-b", participants=("p1", "p2")),
            event("c", "ctx-c", participants=("p3", "p4")),
        )
        self.assertEqual(detect_partial_overlap_candidates(events), ())

    def test_partial_overlap_respects_time_window(self):
        events = (
            event("a", "ctx-a", participants=("p1", "p2"),
                  time="2026-12-01T10:00:00Z"),
            event("b", "ctx-b", participants=("p2", "p3"),
                  time="2027-01-15T10:00:00Z"),
        )
        self.assertEqual(detect_partial_overlap_candidates(events), ())

    def test_partial_overlap_validates_thresholds(self):
        with self.assertRaises(ValueError):
            detect_partial_overlap_candidates((), minimum_shared_participants=True)
        with self.assertRaises(ValueError):
            detect_partial_overlap_candidates((), maximum_elapsed_seconds=0)

    def test_append_rejects_wrong_event_type(self):
        with self.assertRaisesRegex(ValueError, "RelationalEvent"):
            RelationalNeogenesisLedger().append(object())

    def test_digest_stable(self):
        ledger = RelationalNeogenesisLedger()
        ledger.append(event(1, "ctx-a"))
        self.assertEqual(ledger.digest(), ledger.digest())

if __name__ == "__main__":
    unittest.main()
