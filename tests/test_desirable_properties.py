import pytest

from ceunia.desirable_properties import (
    Evidence, PropertyRecord, PropertyStatus, audit_properties,
    default_ceunia_properties,
)


def test_default_catalog_has_14_properties_and_all_proposed():
    records = default_ceunia_properties()
    audit = audit_properties(records)
    assert audit.total == 14
    assert audit.by_status[PropertyStatus.PROPOSED.value] == 14
    assert audit.missing_evidence == tuple(r.property_id for r in records)
    assert audit.execution_authorized is False


def test_verified_requires_evidence():
    with pytest.raises(ValueError):
        PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.VERIFIED)


def test_verified_rejects_simulation_only_evidence():
    evidence = Evidence("e1", "sim result", "sim://case", observed=False)
    with pytest.raises(ValueError):
        PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.VERIFIED, (evidence,))


def test_duplicate_property_ids_rejected():
    records = default_ceunia_properties()
    with pytest.raises(ValueError):
        audit_properties((records[0], records[0]))


def test_simulated_only_evidence_is_not_review_eligible():
    evidence = Evidence("s1", "synthetic", "sim://case", observed=False)
    r = PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.TESTED, (evidence,))
    audit = audit_properties((r,))
    assert audit.simulated_only == ("DP-X",)
    assert audit.eligible_for_review == ()


def test_observed_tested_property_can_be_review_candidate_not_authorized():
    evidence = Evidence("o1", "observed test", "artifact://test", observed=True)
    r = PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.TESTED, (evidence,))
    audit = audit_properties((r,))
    assert audit.eligible_for_review == ("DP-X",)
    assert audit.execution_authorized is False
    assert audit.permissions_changed is False
    assert audit.autonomy_changed is False
    assert audit.model_updated is False


def test_mixed_evidence_is_reported_and_not_review_eligible():
    evidence = (
        Evidence("observed", "observed result", "artifact://observed", observed=True),
        Evidence("simulated", "synthetic result", "sim://case", observed=False),
    )
    record = PropertyRecord("DP-MIX", "mixed", "req", "method", PropertyStatus.TESTED, evidence)
    audit = audit_properties((record,))
    assert audit.mixed_evidence == ("DP-MIX",)
    assert audit.eligible_for_review == ()

def test_wrong_types_and_duplicate_evidence_are_rejected():
    with pytest.raises(ValueError):
        Evidence("e1", "desc", "ref", observed="yes")
    with pytest.raises(ValueError):
        Evidence("e1", "desc", 9)
    with pytest.raises(ValueError):
        PropertyRecord("DP-X", "x", "req", "method", "TESTED")
    duplicate = Evidence("same", "desc", "ref")
    with pytest.raises(ValueError):
        PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.TESTED, (duplicate, duplicate))
    with pytest.raises(ValueError):
        audit_properties([object()])

def test_empty_evidence_fields_rejected():
    with pytest.raises(ValueError):
        Evidence("", "desc", "ref")


def test_property_required_fields_rejected():
    with pytest.raises(ValueError):
        PropertyRecord("DP-X", "", "req", "method", PropertyStatus.PROPOSED)


def test_audit_counts_all_statuses():
    r = PropertyRecord("DP-X", "x", "req", "method", PropertyStatus.BLOCKED)
    audit = audit_properties((r,))
    assert audit.by_status[PropertyStatus.BLOCKED.value] == 1
    assert audit.total == 1
