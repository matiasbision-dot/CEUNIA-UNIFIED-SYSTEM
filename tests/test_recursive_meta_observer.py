"""Tests for CEUNIA bounded recursive meta-observation."""
import unittest
from dataclasses import replace
from datetime import datetime, timezone

from core.memory import CEUNIAMemory
from core.recursive_meta_observer import RecursiveMetaObserver


FIXED = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)


class RejectingMemory:
    def store(self, data):
        return False


class RecursiveMetaObserverTests(unittest.TestCase):
    def setUp(self):
        self.memory = CEUNIAMemory()
        self.observer = RecursiveMetaObserver(
            max_depth=3, memory=self.memory, clock=lambda: FIXED
        )

    def first_order(self, subject="CEUNIA learning cycle"):
        return self.observer.observe(
            subject=subject,
            observed_state="a decision produced an unexpected result",
            observer_method="compare_expected_and_observed_outcomes",
            observer_assumptions=("input evidence is available",),
        )

    def second_order(self, parent):
        return self.observer.observe(
            subject="observation method",
            observed_state="the comparison used an incomplete context",
            observer_method="review_assumptions_and_sources",
            observer_assumptions=("the context may be incomplete",),
            meta_observation="I reviewed how the first observation was constructed.",
            parent=parent,
        )

    def test_records_first_second_and_third_order_chain(self):
        first = self.first_order()
        second = self.second_order(first)
        third = self.observer.observe(
            subject="operational observer model",
            observed_state="the observer relied on a narrow evidence window",
            observer_method="inspect_model_limits_and_blind_spots",
            observer_assumptions=("the self-description is provisional",),
            meta_observation="I reviewed how my method and assumptions shaped the interpretation.",
            self_model="CEUNIA observer v0.2; bounded, fallible, evidence-dependent",
            parent=second,
        )
        self.assertEqual(
            [first.order, second.order, third.order],
            ["first_order", "second_order", "third_order"],
        )
        self.assertTrue(self.observer.verify_chain())
        self.assertEqual(len(self.memory.retrieve_all()), 3)

    def test_independent_root_chains_are_valid(self):
        root_a = self.first_order("stream A")
        self.second_order(root_a)
        root_b = self.first_order("stream B")
        self.second_order(root_b)
        self.assertTrue(self.observer.verify_chain())
        self.assertEqual([event.depth for event in self.observer.history()], [1, 2, 1, 2])

    def test_sibling_branches_from_same_parent_are_valid(self):
        root = self.first_order()
        self.second_order(root)
        self.observer.observe(
            subject="alternative review",
            observed_state="a second independent review",
            observer_method="compare_review_paths",
            meta_observation="I reviewed the same parent through another method.",
            parent=root,
        )
        self.assertTrue(self.observer.verify_chain())

    def test_second_order_requires_explicit_reflection(self):
        first = self.first_order()
        with self.assertRaisesRegex(ValueError, "meta_observation_required"):
            self.observer.observe(
                subject="method", observed_state="review",
                observer_method="inspect", parent=first,
            )

    def test_third_order_requires_operational_self_model(self):
        first = self.first_order()
        second = self.second_order(first)
        with self.assertRaisesRegex(ValueError, "operational_self_model_required"):
            self.observer.observe(
                subject="self-model", observed_state="review",
                observer_method="inspect", meta_observation="reviewed self-model",
                parent=second,
            )

    def test_depth_is_bounded(self):
        first = self.first_order()
        second = self.second_order(first)
        third = self.observer.observe(
            subject="self-model", observed_state="review",
            observer_method="inspect", meta_observation="reviewed self-model",
            self_model="bounded test model", parent=second,
        )
        with self.assertRaisesRegex(ValueError, "maximum_observation_depth_reached"):
            self.observer.observe(
                subject="fourth layer", observed_state="review",
                observer_method="inspect", meta_observation="review again",
                self_model="bounded test model", parent=third,
            )

    def test_parent_must_belong_to_same_observer_history(self):
        external = RecursiveMetaObserver().observe(
            subject="external", observed_state="state", observer_method="method"
        )
        with self.assertRaisesRegex(ValueError, "parent_observation_not_in_this_observer_history"):
            self.observer.observe(
                subject="method", observed_state="review", observer_method="inspect",
                meta_observation="reviewed", parent=external,
            )

    def test_tampered_event_fails_verification(self):
        first = self.first_order()
        self.observer._events[0] = replace(first, observed_state="tampered")
        self.assertFalse(self.observer.verify_chain())

    def test_missing_parent_link_fails_verification(self):
        root = self.first_order()
        child = self.second_order(root)
        self.observer._events[1] = replace(child, parent_hash="0" * 64)
        self.assertFalse(self.observer.verify_chain())

    def test_rejected_memory_write_does_not_commit_event(self):
        observer = RecursiveMetaObserver(memory=RejectingMemory(), clock=lambda: FIXED)
        with self.assertRaisesRegex(RuntimeError, "memory_store_rejected_observation"):
            observer.observe(
                subject="test", observed_state="state", observer_method="method"
            )
        self.assertEqual(observer.history(), ())
        self.assertTrue(observer.verify_chain())

    def test_timezone_naive_clock_is_rejected(self):
        observer = RecursiveMetaObserver(clock=lambda: datetime(2026, 12, 16))
        with self.assertRaisesRegex(ValueError, "timezone_aware_timestamp_required"):
            observer.observe(
                subject="test", observed_state="state", observer_method="method"
            )

    def test_empty_subject_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "subject_required"):
            self.observer.observe(
                subject=" ", observed_state="state", observer_method="method"
            )


if __name__ == "__main__":
    unittest.main()
