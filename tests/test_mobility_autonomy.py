import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from core.mobility import MobilityAssessment
from core.mobility_autonomy import PAAction, PAContext, evaluate_punto_albedrio
from core.mobility_memory import MobilityMemory


NOW = datetime(2026, 12, 11, 12, tzinfo=timezone.utc)


def context(status, **overrides):
    values = dict(
        assessment=MobilityAssessment(status, (), status == "READY_FOR_REVIEW"),
        evidence_ids=("route-1", "quote-1"),
        user_requested_action="ride",
        now=NOW,
    )
    values.update(overrides)
    return PAContext(**values)


class MobilityAutonomyTests(unittest.TestCase):
    def test_missing_details_requests_data(self):
        self.assertEqual(evaluate_punto_albedrio(context("NEEDS_DETAILS")).action,
                         PAAction.REQUEST_MISSING_DATA)

    def test_route_confirmation_is_explicit(self):
        self.assertEqual(evaluate_punto_albedrio(context("ROUTE_CONFIRMATION_REQUIRED")).action,
                         PAAction.REQUEST_ROUTE_CONFIRMATION)

    def test_absent_quote_waits(self):
        self.assertEqual(evaluate_punto_albedrio(context("LIVE_QUOTE_REQUIRED")).action,
                         PAAction.WAIT_FOR_PROVIDER_QUOTE)

    def test_stale_quote_waits_for_refresh(self):
        self.assertEqual(evaluate_punto_albedrio(context("STALE_QUOTE")).action,
                         PAAction.WAIT_FOR_PROVIDER_QUOTE)

    def test_invalid_quote_is_rejected(self):
        self.assertEqual(evaluate_punto_albedrio(context("INVALID_QUOTE")).action,
                         PAAction.REJECT_INCONSISTENT_EVIDENCE)

    def test_valid_quote_advances_only_to_user_review(self):
        decision = evaluate_punto_albedrio(context("READY_FOR_REVIEW"))
        self.assertEqual(decision.action, PAAction.CONTINUE_TO_USER_REVIEW)
        self.assertFalse(decision.execution_authorized)
        self.assertFalse(decision.booking_authorized)
        self.assertFalse(decision.payment_authorized)

    def test_risk_flag_escalates(self):
        decision = evaluate_punto_albedrio(context("READY_FOR_REVIEW", risk_flags=("route_uncertain",)))
        self.assertEqual(decision.action, PAAction.ESCALATE_TO_HUMAN)

    def test_repeated_failures_escalate(self):
        decision = evaluate_punto_albedrio(context("NEEDS_DETAILS", prior_failure_count=3))
        self.assertEqual(decision.action, PAAction.ESCALATE_TO_HUMAN)

    def test_unknown_state_preserves_state(self):
        self.assertEqual(evaluate_punto_albedrio(context("UNKNOWN")).action,
                         PAAction.PRESERVE_STATE)

    def test_same_context_is_deterministic(self):
        first = evaluate_punto_albedrio(context("READY_FOR_REVIEW"))
        second = evaluate_punto_albedrio(context("READY_FOR_REVIEW"))
        self.assertEqual(first.decision_id, second.decision_id)

    def test_naive_timestamp_rejected(self):
        with self.assertRaisesRegex(ValueError, "pa_timestamp_must_be_timezone_aware"):
            evaluate_punto_albedrio(context("READY_FOR_REVIEW", now=datetime(2026, 12, 11, 12)))


class MobilityMemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "mobility.sqlite3"
        self.memory = MobilityMemory(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_case_and_event_are_persisted_and_reopened(self):
        self.memory.create_case("case-1", created_at=NOW)
        self.memory.append_event(
            case_id="case-1", event_type="ROUTE_CONFIRMED", source="user",
            observed_at=NOW, idempotency_key="route-1",
            payload={"origin_ref": "origin-token", "destination_ref": "destination-token"},
        )
        history = MobilityMemory(self.path).get_history("case-1")
        self.assertEqual(len(history["events"]), 1)
        self.assertEqual(history["events"][0]["event_type"], "ROUTE_CONFIRMED")

    def test_event_is_idempotent(self):
        self.memory.create_case("case-1", created_at=NOW)
        args = dict(case_id="case-1", event_type="REQUESTED", source="user",
                    observed_at=NOW, idempotency_key="same", payload={"intent": "Uber"})
        self.assertTrue(self.memory.append_event(**args))
        self.assertFalse(self.memory.append_event(**args))

    def test_idempotency_conflict_is_rejected(self):
        self.memory.create_case("case-1", created_at=NOW)
        args = dict(case_id="case-1", event_type="REQUESTED", source="user",
                    observed_at=NOW, idempotency_key="same", payload={"intent": "Uber"})
        self.memory.append_event(**args)
        with self.assertRaisesRegex(ValueError, "event_idempotency_conflict"):
            self.memory.append_event(**{**args, "payload": {"intent": "other"}})

    def test_event_requires_case(self):
        with self.assertRaisesRegex(ValueError, "mobility_case_must_exist"):
            self.memory.append_event(
                case_id="missing", event_type="REQUESTED", source="user",
                observed_at=NOW, idempotency_key="event", payload={},
            )

    def test_decision_is_stored_and_never_authorizes_execution(self):
        self.memory.create_case("case-1", created_at=NOW)
        decision = evaluate_punto_albedrio(context("READY_FOR_REVIEW"))
        self.assertTrue(self.memory.save_pa_decision("case-1", decision))
        self.assertFalse(self.memory.save_pa_decision("case-1", decision))
        history = self.memory.get_history("case-1")
        self.assertFalse(history["decisions"][0]["booking_authorized"])
        self.assertFalse(history["decisions"][0]["payment_authorized"])

    def test_missing_case_history_rejected(self):
        with self.assertRaisesRegex(ValueError, "mobility_case_not_found"):
            self.memory.get_history("missing")


if __name__ == "__main__":
    unittest.main()
