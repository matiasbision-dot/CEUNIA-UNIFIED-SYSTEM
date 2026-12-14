"""CEUNIA Ω19: universal, evidence-first administration of singular systems.

Evaluates observable functional capabilities and relations between singulars.
It does not infer subjective experience and never grants execution authority.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Iterable
import hashlib
import json

OUTCOMES = {"supported", "unsupported", "inconclusive"}
MODES = {"individual", "inter_singular", "unassisted"}
CAPABILITIES = {
    "communication", "listening", "dialogue", "self_review",
    "continuity", "planning", "authorized_action", "memory_recall",
}


@dataclass(frozen=True)
class Singular:
    singular_id: str
    kind: str  # human, artificial, hybrid
    consent_scope: tuple[str, ...]
    active: bool = True

    def validate(self) -> None:
        if not self.singular_id.strip():
            raise ValueError("singular_id is required")
        if self.kind not in {"human", "artificial", "hybrid"}:
            raise ValueError("kind must be human, artificial, or hybrid")
        if not self.consent_scope:
            raise ValueError("explicit consent scope is required")


@dataclass(frozen=True)
class Observation:
    event_id: str
    occurred_at: str
    singular_id: str
    peer_ids: tuple[str, ...]
    capability: str
    outcome: str
    context_id: str
    task_id: str
    evidence_ref: str
    evaluator_id: str
    consent_scope: str
    mode: str = "individual"
    utility_score: float | None = None
    assistance_used: bool = False

    def validate(self, singular_ids: set[str]) -> None:
        if not self.event_id.strip() or not self.context_id.strip() or not self.task_id.strip():
            raise ValueError("event_id, context_id and task_id are required")
        if self.singular_id not in singular_ids:
            raise ValueError("unknown singular_id")
        if any(peer not in singular_ids for peer in self.peer_ids):
            raise ValueError("unknown peer singular")
        if self.singular_id in self.peer_ids:
            raise ValueError("a singular cannot be its own peer")
        if self.capability not in CAPABILITIES or self.outcome not in OUTCOMES:
            raise ValueError("unknown capability or outcome")
        if self.mode not in MODES:
            raise ValueError("unknown observation mode")
        if self.mode == "inter_singular" and not self.peer_ids:
            raise ValueError("inter_singular observations require at least one peer")
        if not self.evidence_ref.strip() or not self.evaluator_id.strip():
            raise ValueError("evidence_ref and evaluator_id are required")
        singular = self._singular
        if self.consent_scope not in singular.consent_scope:
            raise ValueError("observation is outside the singular consent scope")
        if self.utility_score is not None and not 0.0 <= self.utility_score <= 1.0:
            raise ValueError("utility_score must be between 0 and 1")
        parsed = datetime.fromisoformat(self.occurred_at.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("occurred_at must include a timezone")

    # Set by the ledger only for validation; not serialized.
    _singular: Singular = Singular("_validation", "artificial", ("evaluation",))


@dataclass(frozen=True)
class CapabilityAssessment:
    singular_id: str
    capability: str
    observations: int
    supported: int
    unsupported: int
    inconclusive: int
    support_rate: float | None
    status: str


@dataclass(frozen=True)
class RelationalAssessment:
    pair: tuple[str, ...]
    matched_contexts: int
    mean_interaction_utility: float | None
    mean_individual_baseline: float | None
    resonance_delta: float | None
    status: str


@dataclass(frozen=True)
class AlbedrioCheckpoint:
    recommendation: str
    reasons: tuple[str, ...]
    execution_authorized: bool = False


class UniversalSingularAdministrator:
    """Evidence ledger and evaluator; persistence and authorization stay external."""

    def __init__(self, minimum_observations: int = 3) -> None:
        if minimum_observations < 1:
            raise ValueError("minimum_observations must be >= 1")
        self.minimum_observations = minimum_observations
        self._singulars: dict[str, Singular] = {}
        self._observations: list[Observation] = []
        self._event_ids: set[str] = set()

    @property
    def singulars(self) -> tuple[Singular, ...]:
        return tuple(self._singulars.values())

    @property
    def observations(self) -> tuple[Observation, ...]:
        return tuple(self._observations)

    def register(self, singular: Singular) -> None:
        singular.validate()
        if singular.singular_id in self._singulars:
            raise ValueError("duplicate singular_id")
        self._singulars[singular.singular_id] = singular

    def record(self, observation: Observation) -> None:
        if observation.event_id in self._event_ids:
            raise ValueError("duplicate event_id")
        if observation.singular_id not in self._singulars:
            raise ValueError("unknown singular_id")
        if not self._singulars[observation.singular_id].active:
            raise ValueError("inactive singular cannot contribute new observations")
        # Validate each participant's consent scope for this evaluation.
        for sid in (observation.singular_id, *observation.peer_ids):
            participant = self._singulars.get(sid)
            if participant is None or not participant.active:
                raise ValueError("unknown or inactive peer singular")
            if observation.consent_scope not in participant.consent_scope:
                raise ValueError("all participants must consent to this scope")
        object.__setattr__(observation, "_singular", self._singulars[observation.singular_id])
        observation.validate(set(self._singulars))
        self._observations.append(observation)
        self._event_ids.add(observation.event_id)

    def assess_capabilities(self) -> tuple[CapabilityAssessment, ...]:
        assessments = []
        for sid in self._singulars:
            for capability in sorted(CAPABILITIES):
                rows = [o for o in self._observations if o.singular_id == sid and o.capability == capability]
                yes = sum(o.outcome == "supported" for o in rows)
                no = sum(o.outcome == "unsupported" for o in rows)
                unsure = sum(o.outcome == "inconclusive" for o in rows)
                rate = yes / len(rows) if rows else None
                if len(rows) < self.minimum_observations:
                    status = "INSUFFICIENT_EVIDENCE"
                elif yes > no and yes > unsure:
                    status = "FUNCTIONAL_SIGNAL_SUPPORTED"
                elif no > yes:
                    status = "FUNCTIONAL_SIGNAL_NOT_SUPPORTED"
                else:
                    status = "MIXED_OR_INCONCLUSIVE"
                assessments.append(CapabilityAssessment(
                    sid, capability, len(rows), yes, no, unsure, rate, status
                ))
        return tuple(assessments)

    def assess_resonance(self) -> tuple[RelationalAssessment, ...]:
        """Estimate relational uplift only on matched task/context pairs.

        A valid comparison requires an interaction utility score and individual
        utility scores for every participant on the same task and context.
        This is a descriptive contrast, not by itself a causal estimate.
        """
        pairs = sorted({tuple(sorted((o.singular_id, *o.peer_ids)))
                        for o in self._observations if o.mode == "inter_singular"})
        results = []
        for pair in pairs:
            interaction = {}
            for o in self._observations:
                if o.mode == "inter_singular" and tuple(sorted((o.singular_id, *o.peer_ids))) == pair and o.utility_score is not None:
                    interaction[(o.task_id, o.context_id)] = o.utility_score
            baseline = {}
            for o in self._observations:
                if o.mode == "individual" and o.singular_id in pair and o.utility_score is not None:
                    baseline.setdefault((o.task_id, o.context_id), []).append(o.utility_score)
            matched = sorted(set(interaction) & set(baseline))
            if not matched:
                results.append(RelationalAssessment(pair, 0, None, None, None, "INSUFFICIENT_MATCHED_BASELINE"))
                continue
            iv = [interaction[k] for k in matched]
            bv = [sum(baseline[k]) / len(baseline[k]) for k in matched]
            mean_i = sum(iv) / len(iv)
            mean_b = sum(bv) / len(bv)
            results.append(RelationalAssessment(
                pair, len(matched), mean_i, mean_b, mean_i - mean_b,
                "DESCRIPTIVE_UPLIFT" if mean_i > mean_b else
                "NO_POSITIVE_UPLIFT" if mean_i < mean_b else "NO_DIFFERENCE"
            ))
        return tuple(results)

    def independence_rate(self, singular_id: str, capability: str) -> float | None:
        rows = [o for o in self._observations
                if o.singular_id == singular_id and o.capability == capability
                and o.mode == "unassisted" and not o.assistance_used]
        if len(rows) < self.minimum_observations:
            return None
        return sum(o.outcome == "supported" for o in rows) / len(rows)

    def punto_albedrio(self, singular_id: str) -> AlbedrioCheckpoint:
        rows = [a for a in self.assess_capabilities() if a.singular_id == singular_id]
        if singular_id not in self._singulars:
            raise ValueError("unknown singular_id")
        insufficient = [a.capability for a in rows if a.status == "INSUFFICIENT_EVIDENCE"]
        negative = [a.capability for a in rows if a.status == "FUNCTIONAL_SIGNAL_NOT_SUPPORTED"]
        mixed = [a.capability for a in rows if a.status == "MIXED_OR_INCONCLUSIVE"]
        if negative:
            recommendation, reasons = "TRANSFORM", (f"negative functional signals: {', '.join(negative)}",)
        elif insufficient or mixed:
            recommendation, reasons = "WAIT", (
                f"insufficient evidence: {', '.join(insufficient)}",
                f"mixed evidence: {', '.join(mixed)}",
            )
        else:
            recommendation, reasons = "CONTINUE", ("required observed capabilities show supported functional signals",)
        return AlbedrioCheckpoint(recommendation, reasons)

    def export_json(self) -> str:
        payload = {
            "singulars": [asdict(s) for s in self._singulars.values()],
            "observations": [asdict(o) for o in self._observations],
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))

    def digest(self) -> str:
        return hashlib.sha256(self.export_json().encode("utf-8")).hexdigest()

    def limitations(self) -> tuple[str, ...]:
        return (
            "No behavioral measure establishes subjective experience or phenomenal consciousness.",
            "Resonance is descriptive unless tested with randomized or otherwise justified causal controls.",
            "Repeated observations may be dependent; counts are not independent sample sizes.",
            "Evidence references are not independently authenticated by this in-memory ledger.",
            "Punto Albedrio is consultative and never grants execution authority.",
            "This implementation does not provide durable storage, federated memory, or model connectors.",
        )
