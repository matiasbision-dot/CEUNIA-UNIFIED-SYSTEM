import unittest

from ceunia.desirable_properties import (
    Evidence, PropertyRecord, PropertyStatus, audit_properties,
    default_ceunia_properties,
)


class DesirablePropertiesTests(unittest.TestCase):
    def test_default_catalog_has_14_properties_and_all_proposed(self):
        records = default_ceunia_properties()
        audit = audit_properties(records)
        self.assertEqual(audit.total, 14)
        self.assertEqual(audit.by_status[PropertyStatus.PROPOSED.value], 14)
        self.assertEqual(audit.missing_evidence, tuple(r.property_id for r in records))
        self.assertFalse(audit.execution_authorized)

    def test_verified_requires_evidence(self):
        with self.assertRaises(ValueError):
            PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.VERIFIED)

    def test_verified_rejects_simulation_only_evidence(self):
        evidence = Evidence("e1", "sim result", "sim://case", observed=False)
        with self.assertRaises(ValueError):
            PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.VERIFIED, (evidence,))

    def test_duplicate_property_ids_rejected(self):
        records = default_ceunia_properties()
        with self.assertRaises(ValueError):
            audit_properties((records[0], records[0]))

    def test_simulated_only_evidence_is_not_review_eligible(self):
        evidence = Evidence("s1", "synthetic", "sim://case", observed=False)
        record = PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.TESTED, (evidence,))
        audit = audit_properties((record,))
        self.assertEqual(audit.simulated_only, ("DP-X",))
        self.assertEqual(audit.eligible_for_review, ())

    def test_observed_tested_property_can_be_review_candidate_not_authorized(self):
        evidence = Evidence("o1", "observed test", "artifact://test", observed=True)
        record = PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.TESTED, (evidence,))
        audit = audit_properties((record,))
        self.assertEqual(audit.eligible_for_review, ("DP-X",))
        self.assertFalse(audit.execution_authorized)
        self.assertFalse(audit.permissions_changed)
        self.assertFalse(audit.autonomy_changed)
        self.assertFalse(audit.model_updated)

    def test_mixed_evidence_is_reported_and_not_review_eligible(self):
        evidence = (
            Evidence("observed", "observed result", "artifact://observed", observed=True),
            Evidence("simulated", "synthetic result", "sim://case", observed=False),
        )
        record = PropertyRecord("DP-MIX", "mixed", "req", "method", PropertyStatus.TESTED, evidence)
        audit = audit_properties((record,))
        self.assertEqual(audit.mixed_evidence, ("DP-MIX",))
        self.assertEqual(audit.eligible_for_review, ())

    def test_wrong_types_and_duplicate_evidence_are_rejected(self):
        with self.assertRaises(ValueError):
            Evidence("e1", "desc", "ref", observed="yes")
        with self.assertRaises(ValueError):
            Evidence("e1", "desc", 9)
        with self.assertRaises(ValueError):
            PropertyRecord("DP-X", "x", "req", "method", "TESTED")
        duplicate = Evidence("same", "desc", "ref")
        with self.assertRaises(ValueError):
            PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.TESTED, (duplicate, duplicate))
        with self.assertRaises(ValueError):
            audit_properties([object()])

    def test_empty_evidence_fields_rejected(self):
        with self.assertRaises(ValueError):
            Evidence("", "desc", "ref")

    def test_property_required_fields_rejected(self):
        with self.assertRaises(ValueError):
            PropertyRecord("DP-X", "", "req", "method", PropertyStatus.PROPOSED)

    def test_audit_counts_all_statuses(self):
        record = PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.BLOCKED)
        audit = audit_properties((record,))
        self.assertEqual(audit.by_status[PropertyStatus.BLOCKED.value], 1)
        self.assertEqual(audit.total, 1)


if __name__ == "__main__":
    unittest.main()
