"""CEUNIA Learning Continuum: evidence-first integration boundary."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import json
import math
import re
from typing import Optional

from .neogenesis_runtime import EvidenceLevel, EvolutionDecision, NeogenesisRuntime


class MetricDirection(str, Enum):
    LOWER = "lower"
    HIGHER = "higher"


class AssessmentStatus(str, Enum):
    INCOMPARABLE = "incomparable"
    HOLD = "hold"
    NEGATIVE_RESULT = "negative_result"
    NO_DEMONSTRATED_GAIN = "no_demonstrated_gain"
    REVIEW_REQUIRED = "review_required"
    SYNTHETIC_ONLY = "synthetic_only"


@dataclass(frozen=True)
class EvidenceRecord:
    record_id: str
    module: str
    domain: str
    task_family: str
    protocol: str
    comparison_group: str
    metric: str
    value: float
    unit: str
    direction: MetricDirection | str
    sample_size: int
    evidence_level: EvidenceLevel | str
    scope: str
    observed_at: str
    artifact_sha256: Optional[str] = None
    evidence_refs: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()

    def __post_init__(self):
        required = ("record_id", "module", "domain", "task_family", "protocol",
                    "comparison_group", "metric", "unit", "scope", "observed_at")
        for name in required:
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name}_required")
        if isinstance(self.value, bool) or not isinstance(self.value, (int, float)):
            raise ValueError("invalid_metric_value")
        if not math.isfinite(float(self.value)):
            raise ValueError("metric_value_must_be_finite")
        if isinstance(self.sample_size, bool) or not isinstance(self.sample_size, int) or self.sample_size < 1:
            raise ValueError("invalid_sample_size")
        direction = _value(self.direction)
        if direction not in {item.value for item in MetricDirection}:
            raise ValueError("invalid_metric_direction")
        level = _value(self.evidence_level)
        if level not in {item.value for item in EvidenceLevel}:
            raise ValueError("invalid_evidence_level")
        try:
            parsed = datetime.fromisoformat(self.observed_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("observed_at_must_be_iso8601") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("observed_at_must_include_timezone")
        if self.artifact_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", self.artifact_sha256):
            raise ValueError("invalid_artifact_sha256")
        if any(not isinstance(ref, str) or not ref.strip() for ref in self.evidence_refs):
            raise ValueError("invalid_evidence_reference")
        if any(not isinstance(item, str) or not item.strip() for item in self.limitations):
            raise ValueError("invalid_limitation")


@dataclass(frozen=True)
class Assessment:
    status: AssessmentStatus
    delta: Optional[float]
    favorable: Optional[bool]
    comparable: bool
    promotion_authorized: bool
    reasons: tuple[str, ...]


def _value(value):
    return value.value if isinstance(value, Enum) else str(value)


def assess_pair(baseline: EvidenceRecord, candidate: EvidenceRecord) -> Assessment:
    """Describe a pair only when its domain and comparison cohort align."""
    dimensions = (
        ("domain", baseline.domain, candidate.domain),
        ("task_family", baseline.task_family, candidate.task_family),
        ("protocol", baseline.protocol, candidate.protocol),
        ("comparison_group", baseline.comparison_group, candidate.comparison_group),
        ("metric", baseline.metric, candidate.metric),
        ("unit", baseline.unit, candidate.unit),
        ("direction", _value(baseline.direction), _value(candidate.direction)),
        ("scope", baseline.scope, candidate.scope),
    )
    mismatches = tuple(f"incompatible_{name}" for name, left, right in dimensions if left != right)
    if mismatches:
        return Assessment(AssessmentStatus.INCOMPARABLE, None, None, False, False, mismatches)

    baseline_level = _value(baseline.evidence_level)
    candidate_level = _value(candidate.evidence_level)
    if "negative" in (baseline_level, candidate_level):
        return Assessment(AssessmentStatus.NEGATIVE_RESULT, None, None, True, False,
                          ("negative_evidence_preserved",))
    if "unknown" in (baseline_level, candidate_level) or "provisional" in (baseline_level, candidate_level):
        return Assessment(AssessmentStatus.HOLD, None, None, True, False,
                          ("evidence_not_yet_verified",))

    delta = float(candidate.value) - float(baseline.value)
    favorable = delta < 0 if _value(candidate.direction) == "lower" else delta > 0
    if not favorable:
        return Assessment(AssessmentStatus.NO_DEMONSTRATED_GAIN, delta, False, True, False,
                          ("candidate_did_not_improve_metric",))
    if candidate.scope == "synthetic":
        return Assessment(AssessmentStatus.SYNTHETIC_ONLY, delta, True, True, False,
                          ("synthetic_result_only", "independent_domain_transfer_not_established"))
    return Assessment(AssessmentStatus.REVIEW_REQUIRED, delta, True, True, False,
                      ("human_review_required", "no_automatic_promotion"))


class LearningContinuum:
    """Evidence coordinator with append-only NEOGÉNESIS / PA recording."""

    def __init__(self, runtime: Optional[NeogenesisRuntime] = None):
        self.runtime = runtime if runtime is not None else NeogenesisRuntime()

    def evaluate(self, *, baseline: EvidenceRecord, candidate: EvidenceRecord,
                 event_prefix: str, occurred_at: str,
                 pa_decision: EvolutionDecision | str, rationale: str) -> Assessment:
        if not isinstance(event_prefix, str) or not event_prefix.strip():
            raise ValueError("event_prefix_required")
        assessment = assess_pair(baseline, candidate)
        level = (
            EvidenceLevel.NEGATIVE
            if assessment.status in {
                AssessmentStatus.NEGATIVE_RESULT,
                AssessmentStatus.NO_DEMONSTRATED_GAIN,
            }
            else EvidenceLevel.VERIFIED
            if assessment.comparable and assessment.delta is not None
            else EvidenceLevel.UNKNOWN
        )
        summary = {
            "status": assessment.status.value,
            "baseline_record": baseline.record_id,
            "candidate_record": candidate.record_id,
            "comparison_group": baseline.comparison_group,
            "delta": assessment.delta,
            "favorable": assessment.favorable,
            "promotion_authorized": False,
            "reasons": list(assessment.reasons),
        }
        refs = tuple(dict.fromkeys(baseline.evidence_refs + candidate.evidence_refs))
        self.runtime.evaluate(
            event_id=f"{event_prefix}-evaluation", occurred_at=occurred_at,
            content=json.dumps(summary, sort_keys=True, separators=(",", ":")),
            evidence_level=level, evidence_refs=refs,
        )
        self.runtime.punto_albedrio(
            event_id=f"{event_prefix}-pa", occurred_at=occurred_at,
            decision=pa_decision, rationale=rationale, evidence_refs=refs,
        )
        return assessment
