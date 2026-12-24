"""Deterministic, evidence-aware META-COHERENCE Ω assessment.

This module evaluates correspondence across intent, attention, authorized action,
outcomes and an ordered trajectory. It does not infer truth, success, autonomy,
or subjective consciousness, and deliberately emits no composite score.
"""
from __future__ import annotations

from datetime import datetime
from math import isfinite
from typing import Any

_EVENT_KINDS = {
    "INTENT_SET", "ATTENTION_ALLOCATED", "OBSERVATION_RECORDED",
    "INTENT_REVISED", "ACTION_AUTHORIZED", "ACTION_EXECUTED",
    "OUTCOME_MEASURED", "LEARNING_RECORDED",
}
_ACTION_STATUSES = {"PROPOSED", "AUTHORIZED", "EXECUTED", "ABSTAINED"}
_OUTCOME_STATUSES = {"OBSERVED", "UNKNOWN", "NOT_OBSERVED"}


def _objects(payload: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value = payload.get(key, [])
    if not isinstance(value, list) or any(not isinstance(x, dict) for x in value):
        raise ValueError(f"{key}_must_be_a_list_of_objects")
    return value


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_required")
    return value.strip()


def _positive_int(value: Any, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{field}_must_be_a_positive_integer")
    return value


def _unique(items: list[dict[str, Any]], key: str, label: str) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in items:
        identifier = _required_text(item.get(key), f"{label}_id")
        if identifier in result:
            raise ValueError(f"duplicate_{label}_id:{identifier}")
        result[identifier] = item
    return result


def _evidence_refs(item: dict[str, Any], field: str) -> list[str]:
    refs = item.get(field, [])
    if not isinstance(refs, list) or any(not isinstance(x, str) or not x.strip() for x in refs):
        raise ValueError(f"{field}_must_be_a_list_of_nonempty_strings")
    return [x.strip() for x in refs]


def assess_meta_coherence(assessment: dict[str, Any]) -> dict[str, Any]:
    """Return dimension-level diagnostics; never authorize or execute actions."""
    if not isinstance(assessment, dict):
        raise ValueError("assessment_must_be_an_object")
    assessment_id = _required_text(assessment.get("assessment_id"), "assessment_id")
    method = assessment.get("method")
    if not isinstance(method, dict):
        raise ValueError("method_must_be_an_object")
    method_id = _required_text(method.get("method_id"), "method_id")
    method_version = _required_text(method.get("method_version"), "method_version")
    reviewer_id = _required_text(method.get("reviewer_id"), "reviewer_id")
    created_at = _required_text(method.get("created_at"), "created_at")
    try:
        parsed_created_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("created_at_must_be_iso8601") from exc
    if parsed_created_at.tzinfo is None:
        raise ValueError("created_at_must_be_timezone_aware")
    intent = assessment.get("intent")
    if not isinstance(intent, dict):
        raise ValueError("intent_must_be_an_object")
    intent_id = _required_text(intent.get("intent_id"), "intent_id")
    current_version = _positive_int(intent.get("version"), "intent_version")
    _required_text(intent.get("purpose"), "intent_purpose")

    criteria = _objects(intent, "criteria")
    attention = _objects(assessment, "attention")
    actions = _objects(assessment, "actions")
    outcomes = _objects(assessment, "outcomes")
    trajectory = _objects(assessment, "trajectory")

    criterion_index = _unique(criteria, "criterion_id", "criterion")
    for criterion_id, criterion in criterion_index.items():
        _required_text(criterion.get("description"), f"criterion_description:{criterion_id}")
    attention_index = _unique(attention, "observation_id", "observation")
    action_index = _unique(actions, "action_id", "action")
    outcome_index = _unique(outcomes, "action_id", "outcome")

    findings: list[dict[str, str]] = []
    if not criterion_index:
        findings.append({"dimension": "attention_intention", "code": "NO_INTENT_CRITERIA", "subject": intent_id})

    # Attention is evaluated against declared intent criteria, not against volume.
    observed_criteria: set[str] = set()
    evidence_backed_attention: list[float] = []
    for observation_id, item in attention_index.items():
        criterion_id = _required_text(item.get("criterion_id"), "attention_criterion_id")
        version = _positive_int(item.get("intent_version"), "attention_intent_version")
        if version > current_version:
            findings.append({"dimension": "attention_intention", "code": "FUTURE_INTENT_VERSION", "subject": observation_id})
        if criterion_id not in criterion_index:
            findings.append({"dimension": "attention_intention", "code": "UNKNOWN_INTENT_CRITERION", "subject": observation_id})
        relevance = item.get("relevance")
        if isinstance(relevance, bool) or not isinstance(relevance, (int, float)) or not isfinite(float(relevance)) or not 0 <= float(relevance) <= 1:
            raise ValueError(f"attention_relevance_must_be_between_0_and_1:{observation_id}")
        observed = item.get("observed")
        if not isinstance(observed, bool):
            raise ValueError(f"attention_observed_must_be_boolean:{observation_id}")
        evidence_ref = item.get("evidence_ref")
        if observed and (not isinstance(evidence_ref, str) or not evidence_ref.strip()):
            findings.append({"dimension": "attention_intention", "code": "OBSERVATION_WITHOUT_EVIDENCE", "subject": observation_id})
        elif observed and criterion_id in criterion_index:
            observed_criteria.add(criterion_id)
            evidence_backed_attention.append(float(relevance))

    for criterion_id in criterion_index:
        if criterion_id not in observed_criteria:
            findings.append({"dimension": "attention_intention", "code": "INTENT_CRITERION_UNATTENDED", "subject": criterion_id})

    # Actions must reference attention and carry explicit authorization state.
    executed_action_ids: set[str] = set()
    authorized_executions = 0
    for action_id, item in action_index.items():
        version = _positive_int(item.get("intent_version"), "action_intent_version")
        if version > current_version:
            findings.append({"dimension": "intention_action", "code": "ACTION_USES_FUTURE_INTENT", "subject": action_id})
        status = item.get("status")
        if status not in _ACTION_STATUSES:
            raise ValueError(f"invalid_action_status:{action_id}")
        authorized = item.get("authorized")
        if not isinstance(authorized, bool):
            raise ValueError(f"action_authorized_must_be_boolean:{action_id}")
        refs = _evidence_refs(item, "attention_refs")
        if not refs:
            findings.append({"dimension": "intention_action", "code": "ACTION_WITHOUT_ATTENTION_REFERENCE", "subject": action_id})
        for ref in refs:
            if ref not in attention_index:
                findings.append({"dimension": "intention_action", "code": "ACTION_REFERENCES_UNKNOWN_ATTENTION", "subject": f"{action_id}:{ref}"})
            elif not attention_index[ref].get("observed") or not str(attention_index[ref].get("evidence_ref", "")).strip():
                findings.append({"dimension": "intention_action", "code": "ACTION_REFERENCES_UNSUPPORTED_ATTENTION", "subject": f"{action_id}:{ref}"})
        if status == "AUTHORIZED" and not authorized:
            findings.append({"dimension": "intention_action", "code": "AUTHORIZATION_STATE_MISMATCH", "subject": action_id})
        if status == "PROPOSED" and authorized:
            findings.append({"dimension": "intention_action", "code": "PROPOSED_ACTION_MARKED_AUTHORIZED", "subject": action_id})
        if status == "EXECUTED":
            executed_action_ids.add(action_id)
            if not authorized:
                findings.append({"dimension": "intention_action", "code": "UNAUTHORIZED_EXECUTION", "subject": action_id})
            else:
                authorized_executions += 1

    # Outcomes remain unknown until observed with evidence.
    evidence_backed_outcomes = 0
    for action_id, outcome in outcome_index.items():
        if action_id not in action_index:
            findings.append({"dimension": "action_outcome", "code": "OUTCOME_FOR_UNKNOWN_ACTION", "subject": action_id})
            continue
        status = outcome.get("status")
        if status not in _OUTCOME_STATUSES:
            raise ValueError(f"invalid_outcome_status:{action_id}")
        refs = _evidence_refs(outcome, "evidence_refs")
        if status == "OBSERVED":
            if refs:
                evidence_backed_outcomes += 1
            else:
                findings.append({"dimension": "action_outcome", "code": "OBSERVED_OUTCOME_WITHOUT_EVIDENCE", "subject": action_id})
    for action_id in executed_action_ids:
        if action_id not in outcome_index:
            findings.append({"dimension": "action_outcome", "code": "EXECUTED_ACTION_OUTCOME_PENDING", "subject": action_id})

    # The trajectory is an ordered explanation, not a proof of external time.
    last_sequence = 0
    last_version = 0
    revisions = 0
    event_ids: set[str] = set()
    intent_set_seen = False
    for event in trajectory:
        event_id = _required_text(event.get("event_id"), "trajectory_event_id")
        if event_id in event_ids:
            raise ValueError(f"duplicate_trajectory_event_id:{event_id}")
        event_ids.add(event_id)
        sequence = event.get("sequence")
        if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence <= last_sequence:
            findings.append({"dimension": "trajectory", "code": "NON_MONOTONIC_SEQUENCE", "subject": event_id})
        else:
            last_sequence = sequence
        kind = event.get("kind")
        if kind not in _EVENT_KINDS:
            raise ValueError(f"invalid_trajectory_event_kind:{event_id}")
        version = _positive_int(event.get("intent_version"), "trajectory_intent_version")
        if version > current_version or version < last_version:
            findings.append({"dimension": "trajectory", "code": "NON_MONOTONIC_INTENT_VERSION", "subject": event_id})
        if kind == "INTENT_SET":
            intent_set_seen = True
            if version != 1:
                findings.append({"dimension": "trajectory", "code": "INITIAL_INTENT_VERSION_NOT_ONE", "subject": event_id})
        if kind == "INTENT_REVISED":
            revisions += 1
            reason = event.get("reason")
            refs = _evidence_refs(event, "evidence_refs")
            if not isinstance(reason, str) or not reason.strip() or not refs:
                findings.append({"dimension": "trajectory", "code": "INTENT_REVISION_WITHOUT_REASON_AND_EVIDENCE", "subject": event_id})
            if last_version and version != last_version + 1:
                findings.append({"dimension": "trajectory", "code": "INTENT_REVISION_VERSION_GAP", "subject": event_id})
        elif last_version and version != last_version and kind != "INTENT_SET":
            findings.append({"dimension": "trajectory", "code": "VERSION_CHANGE_WITHOUT_REVISION_EVENT", "subject": event_id})
        last_version = max(last_version, version)

    if not trajectory:
        findings.append({"dimension": "trajectory", "code": "TRAJECTORY_NOT_RECORDED", "subject": assessment_id})
    elif not intent_set_seen:
        findings.append({"dimension": "trajectory", "code": "INTENT_SET_EVENT_MISSING", "subject": assessment_id})
    if trajectory and last_version != current_version:
        findings.append({"dimension": "trajectory", "code": "CURRENT_INTENT_VERSION_NOT_IN_TRAJECTORY", "subject": assessment_id})

    criteria_total = len(criterion_index)
    coverage = (len(observed_criteria) / criteria_total) if criteria_total else None
    mean_relevance = (sum(evidence_backed_attention) / len(evidence_backed_attention)) if evidence_backed_attention else None
    executed_total = len(executed_action_ids)
    outcome_coverage = (len(executed_action_ids & set(outcome_index)) / executed_total) if executed_total else None

    dimensions = {
        "attention_intention": {
            "criteria_total": criteria_total,
            "criteria_observed_with_evidence": len(observed_criteria),
            "evidence_coverage": coverage,
            "evidence_backed_observations": len(evidence_backed_attention),
            "mean_relevance": mean_relevance,
        },
        "intention_action": {
            "actions_total": len(action_index),
            "executed_actions": executed_total,
            "authorized_executions": authorized_executions,
        },
        "action_outcome": {
            "executed_actions": executed_total,
            "outcomes_recorded": len(executed_action_ids & set(outcome_index)),
            "outcome_coverage": outcome_coverage,
            "evidence_backed_outcomes": evidence_backed_outcomes,
        },
        "meta_evaluation": {
            "method_id": method_id,
            "method_version": method_version,
            "reviewer_id": reviewer_id,
            "created_at": created_at,
        },
        "trajectory": {
            "events_total": len(trajectory),
            "intent_revisions": revisions,
            "intent_version_current": current_version,
        },
    }
    counts = {name: sum(1 for item in findings if item["dimension"] == name)
              for name in dimensions}
    return {
        "assessment_id": assessment_id,
        "intent_id": intent_id,
        "status": "REVIEW_REQUIRED" if findings else "STRUCTURALLY_COHERENT",
        "dimensions": dimensions,
        "finding_counts": counts,
        "findings": findings,
        "interpretation": {
            "score": None,
            "success_inferred": False,
            "subjective_consciousness_inferred": False,
            "authorization_granted": False,
            "note": "Structural correspondence only; evidence coverage is not truth or success.",
        },
    }
