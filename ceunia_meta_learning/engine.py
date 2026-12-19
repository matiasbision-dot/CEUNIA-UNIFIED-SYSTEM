"""CEUNIA Meta-Learning and Meta-Transmission kernel.

Standard-library only. This module records learning and teaching evidence;
it does not autonomously change policies, execute external actions, or claim
subjective consciousness.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from statistics import mean
from typing import Any, Dict, List, Optional, Sequence


CONSTITUTIVE_PILLARS = (
    "vida",
    "conciencia",
    "libertad",
    "amor",
    "sabiduria",
    "belleza",
    "armonia",
    "alegria",
)


def _score(value: Optional[float], name: str) -> Optional[float]:
    if value is None:
        return None
    value = float(value)
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be between 0 and 1")
    return value


def _threshold(value: float, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a number between 0 and 1")
    value = float(value)
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be between 0 and 1")
    return value


def _timestamp(value: Optional[str]) -> str:
    if value is None:
        return datetime.now(timezone.utc).isoformat()
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.isoformat()


@dataclass(frozen=True)
class PrincipleGate:
    """Non-compensatory gate: every pillar and coherence must pass."""

    pillars: Dict[str, bool]
    coherence: bool
    rationale: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.pillars, dict):
            raise ValueError("pillars must be a dictionary of booleans")
        missing = set(CONSTITUTIVE_PILLARS) - set(self.pillars)
        extra = set(self.pillars) - set(CONSTITUTIVE_PILLARS)
        if missing or extra:
            raise ValueError(
                f"pillars must contain exactly {CONSTITUTIVE_PILLARS}; "
                f"missing={sorted(missing)}, extra={sorted(extra)}"
            )
        if any(type(value) is not bool for value in self.pillars.values()):
            raise ValueError("every pillar value must be an actual boolean")
        if type(self.coherence) is not bool:
            raise ValueError("coherence must be an actual boolean")

    @property
    def eligible(self) -> bool:
        return self.coherence and all(self.pillars.values())


@dataclass(frozen=True)
class LearningEpisode:
    objective: str
    method: str
    evidence_refs: Sequence[str]
    context: str
    outcome_before: Optional[float]
    outcome_after: Optional[float]
    limitations: Sequence[str] = field(default_factory=tuple)
    gate: Optional[PrincipleGate] = None
    timestamp: Optional[str] = None
    episode_id: str = ""

    def __post_init__(self) -> None:
        if not self.objective.strip() or not self.method.strip():
            raise ValueError("objective and method are required")
        object.__setattr__(self, "outcome_before", _score(self.outcome_before, "outcome_before"))
        object.__setattr__(self, "outcome_after", _score(self.outcome_after, "outcome_after"))
        object.__setattr__(self, "timestamp", _timestamp(self.timestamp))
        if not self.episode_id:
            object.__setattr__(self, "episode_id", f"learn-{self.timestamp}")


@dataclass(frozen=True)
class TeachingAttempt:
    lesson_id: str
    learner_ref: str
    pre_assessment: float
    post_assessment: float
    retention_assessment: Optional[float] = None
    transfer_assessment: Optional[float] = None
    teach_back_assessment: Optional[float] = None
    evidence_refs: Sequence[str] = field(default_factory=tuple)
    gate: Optional[PrincipleGate] = None
    timestamp: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.lesson_id.strip() or not self.learner_ref.strip():
            raise ValueError("lesson_id and pseudonymous learner_ref are required")
        for key in (
            "pre_assessment", "post_assessment", "retention_assessment",
            "transfer_assessment", "teach_back_assessment",
        ):
            object.__setattr__(self, key, _score(getattr(self, key), key))
        object.__setattr__(self, "timestamp", _timestamp(self.timestamp))


class MetaLearningEngine:
    """Evidence ledger and descriptive evaluator for learning-to-teach cycles.

    Recommendations are descriptive only. A human retains the Punto Albedrío
    authorization gate for policy changes and all external side effects.
    """

    def __init__(
        self,
        *,
        learning_gain_threshold: float = 0.10,
        attainment_threshold: float = 0.70,
    ) -> None:
        self.learning_gain_threshold = _threshold(
            learning_gain_threshold, "learning_gain_threshold"
        )
        self.attainment_threshold = _threshold(
            attainment_threshold, "attainment_threshold"
        )
        self.learning_episodes: List[LearningEpisode] = []
        self.teaching_attempts: List[TeachingAttempt] = []

    def record_learning(self, episode: LearningEpisode) -> Dict[str, Any]:
        if episode.gate is not None and not episode.gate.eligible:
            return {
                "status": "PA_HOLD",
                "reason": "Principle gate did not pass; episode not added to the learning ledger.",
                "episode_id": episode.episode_id,
            }
        self.learning_episodes.append(episode)
        delta = None
        if episode.outcome_before is not None and episode.outcome_after is not None:
            delta = episode.outcome_after - episode.outcome_before
        return {
            "status": "RECORDED",
            "episode_id": episode.episode_id,
            "outcome_delta": delta,
            "evidence_count": len(episode.evidence_refs),
            "limitations_count": len(episode.limitations),
        }

    def record_teaching(self, attempt: TeachingAttempt) -> Dict[str, Any]:
        if attempt.gate is not None and not attempt.gate.eligible:
            return {
                "status": "PA_HOLD",
                "reason": "Principle gate did not pass; teaching attempt not added.",
                "lesson_id": attempt.lesson_id,
            }
        self.teaching_attempts.append(attempt)
        return {
            "status": "RECORDED",
            "lesson_id": attempt.lesson_id,
            "learning_gain": attempt.post_assessment - attempt.pre_assessment,
            "retention": attempt.retention_assessment,
            "transfer": attempt.transfer_assessment,
            "teach_back": attempt.teach_back_assessment,
        }

    def report(self) -> Dict[str, Any]:
        """Return separate dimensions; do not hide weak dimensions in an average."""
        gains = [a.post_assessment - a.pre_assessment for a in self.teaching_attempts]
        dimensions = {
            "learning_gain": gains,
            "retention": [a.retention_assessment for a in self.teaching_attempts
                          if a.retention_assessment is not None],
            "transfer": [a.transfer_assessment for a in self.teaching_attempts
                         if a.transfer_assessment is not None],
            "teach_back": [a.teach_back_assessment for a in self.teaching_attempts
                           if a.teach_back_assessment is not None],
        }
        stats = {
            key: {
                "n": len(values),
                "mean": mean(values) if values else None,
                "min": min(values) if values else None,
                "max": max(values) if values else None,
            }
            for key, values in dimensions.items()
        }
        learning_deltas = [
            e.outcome_after - e.outcome_before
            for e in self.learning_episodes
            if e.outcome_before is not None and e.outcome_after is not None
        ]
        return {
            "schema": "ceunia.meta_learning_report.v1",
            "learning_episode_count": len(self.learning_episodes),
            "teaching_attempt_count": len(self.teaching_attempts),
            "learning_method_delta": {
                "n": len(learning_deltas),
                "mean": mean(learning_deltas) if learning_deltas else None,
            },
            "teaching_dimensions": stats,
            "thresholds": {
                "learning_gain_minimum_delta": self.learning_gain_threshold,
                "attainment_minimum_score": self.attainment_threshold,
                "status": "INITIAL_ENGINEERING_PARAMETERS_NOT_SCIENTIFICALLY_CALIBRATED",
            },
            "teach_to_teach_observed": any(
                a.teach_back_assessment is not None
                and a.teach_back_assessment >= self.attainment_threshold
                for a in self.teaching_attempts
            ),
            "decision": self._decision(stats),
            "limitations": [
                "Descriptive evidence only; no causal claim from uncontrolled observations.",
                "A high teach-back score is a proxy, not proof of durable independent teaching.",
                "No claim of subjective consciousness or autonomous agency.",
                "External actions and policy changes require human authorization at Punto Albedrío.",
            ],
        }

    def _decision(self, stats: Dict[str, Dict[str, Any]]) -> str:
        required = ("learning_gain", "retention", "transfer", "teach_back")
        if any(stats[key]["n"] == 0 for key in required):
            return "PA_HOLD_INSUFFICIENT_EVIDENCE"
        if stats["learning_gain"]["mean"] < self.learning_gain_threshold:
            return "REVISE_TEACHING_METHOD"
        attainment = ("retention", "transfer", "teach_back")
        if any(stats[key]["mean"] < self.attainment_threshold for key in attainment):
            return "REVISE_TEACHING_METHOD"
        return "CANDIDATE_FOR_HUMAN_REVIEW"

    def export(self) -> Dict[str, Any]:
        """JSON-compatible audit export. Caller decides where/how to persist."""
        return {
            "schema": "ceunia.meta_learning_ledger.v1",
            "learning_episodes": [asdict(x) for x in self.learning_episodes],
            "teaching_attempts": [asdict(x) for x in self.teaching_attempts],
            "report": self.report(),
        }
