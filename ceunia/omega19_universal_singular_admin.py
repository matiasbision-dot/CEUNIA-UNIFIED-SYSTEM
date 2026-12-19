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
import math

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
        if not isinstance(self.singular_id, str) or not self.singular_id.strip():
            raise ValueError("singular_id is required")
        if not isinstance(self.kind, str) or self.kind not in {"human", "artificial", "hybrid"}:
            raise ValueError("kind must be human, artificial, or hybrid")
        if (not isinstance(self.consent_scope, tuple) or not self.consent_scope
                or any(not isinstance(scope, str) or not scope.strip() for scope in self.consent_scope)):
            raise ValueError("explicit consent scope is required")
        if len(set(self.consent_scope)) != len(self.consent_scope):
            raise ValueError("duplicate consent scopes are not allowed")
        if not isinstance(self.active, bool):
            raise ValueError("active must be boolean")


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

    def validate(self, singular_ids: set[str], consent_scopes: tuple[str, ...]) -> None:
        required_strings = (
            self.event_id, self.singular_id, self.context_id, self.task_id,
            self.capability, self.outcome, self.evidence_ref, self.evaluator_id,
            self.consent_scope, self.mode,
        )
        if any(not isinstance(value, str) or not value.strip() for value in required_strings):
            raise ValueError("observation identity, context, task and evidence fields are required")
        if not isinstance(self.peer_ids, tuple) or any(
            not isinstance(peer, str) or not peer.strip() for peer in self.peer_ids
        ):
            raise ValueError("peer_ids must be a tuple of nonempty strings")
        if len(set(self.peer_ids)) != len(self.peer_ids):
            raise ValueError("duplicate peer singulars are not allowed")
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
        if self.consent_scope not in consent_scopes:
            raise ValueError("observation is outside the singular consent scope")
        if not isinstance(self.assistance_used, bool):
            raise ValueError("assistance_used must be boolean")
        if self.utility_score is not None and (
            isinstance(self.utility_score, bool)
            or not isinstance(self.utility_score, (int, float))
            or not math.isfinite(float(self.utility_score))
            or not 0.0 <= self.utility_score <= 1.0
        ):
            raise ValueError("utility_score must be finite and between 0 and 1")
        if not isinstance(self.occurred_at, str):
            raise ValueError("occurred_at must be an ISO timestamp string")
        parsed = datetime.fromisoformat(self.occurred_at.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("occurred_at must include a timezone")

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
        if (isinstance(minimum_observations, bool)
                or not isinstance(minimum_observations, int)
                or minimum_observations < 1):
            raise ValueError("minimum_observations must be a positive integer")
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
        if not isinstance(singular, Singular):
            raise ValueError("singular_must_be_a_Singular_instance")
        singular.validate()
        if singular.singular_id in self._singulars:
            raise ValueError("duplicate singular_id")
        self._singulars[singular.singular_id] = singular

    def record(self, observation: Observation) -> None:
        if not isinstance(observation, Observation):
            raise ValueError("observation_must_be_an_Observation_instance")
        if not isinstance(observation.event_id, str) or not observation.event_id.strip():
            raise ValueError("event_id_required")
        if not isinstance(observation.singular_id, str) or not observation.singular_id.strip():
            raise ValueError("singular_id_required")
        if not isinstance(observation.peer_ids, tuple) or any(
            not isinstance(peer, str) or not peer.strip() for peer in observation.peer_ids
        ):
            raise ValueError("peer_ids_must_be_tuple_of_nonempty_strings")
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
        observation.validate(
            set(self._singulars),
            self._singulars[observation.singular_id].consent_scope,
        )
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
        """Compare interaction against every participant's matched solo baseline.

        Repeated trials are averaged within task/context cells. A cell is
        eligible only when every participant has individual baseline data.
        This descriptive contrast is not by itself a causal estimate.
        """
        pairs = sorted({
            tuple(sorted((o.singular_id, *o.peer_ids)))
            for o in self._observations if o.mode == "inter_singular"
        })
        results = []
        for pair in pairs:
            interaction: dict[tuple[str, str], list[float]] = {}
            for o in self._observations:
                key_pair = tuple(sorted((o.singular_id, *o.peer_ids)))
                if o.mode == "inter_singular" and key_pair == pair and o.utility_score is not None:
                    interaction.setdefault((o.task_id, o.context_id), []).append(o.utility_score)

            solo: dict[str, dict[tuple[str, str], list[float]]] = {
                sid: {} for sid in pair
            }
            for o in self._observations:
                if o.mode == "individual" and o.singular_id in solo and o.utility_score is not None:
                    solo[o.singular_id].setdefault((o.task_id, o.context_id), []).append(o.utility_score)

            matched = [
                key for key in interaction
                if all(key in solo[sid] for sid in pair)
            ]
            if not matched:
                results.append(RelationalAssessment(
                    pair, 0, None, None, None, "INSUFFICIENT_MATCHED_BASELINE"
                ))
                continue

            interaction_cells = [
                sum(interaction[key]) / len(interaction[key]) for key in matched
            ]
            baseline_cells = [
                sum(sum(solo[sid][key]) / len(solo[sid][key]) for sid in pair) / len(pair)
                for key in matched
            ]
            mean_i = sum(interaction_cells) / len(interaction_cells)
            mean_b = sum(baseline_cells) / len(baseline_cells)
            results.append(RelationalAssessment(
                pair, len(matched), mean_i, mean_b, mean_i - mean_b,
                "DESCRIPTIVE_UPLIFT" if mean_i > mean_b else
                "NO_POSITIVE_UPLIFT" if mean_i < mean_b else "NO_DIFFERENCE"
            ))
        return tuple(results)

    def independence_rate(self, singular_id: str, capability: str) -> float | None:
        if not isinstance(singular_id, str) or not singular_id.strip():
            raise ValueError("singular_id_required")
        if singular_id not in self._singulars:
            raise ValueError("unknown singular_id")
        if not isinstance(capability, str) or capability not in CAPABILITIES:
            raise ValueError("unknown capability")
        rows = [o for o in self._observations
                if o.singular_id == singular_id and o.capability == capability
                and o.mode == "unassisted" and not o.assistance_used]
        if len(rows) < self.minimum_observations:
            return None
        return sum(o.outcome == "supported" for o in rows) / len(rows)

    def punto_albedrio(
        self,
        singular_id: str,
        required_capabilities: Iterable[str] = ("communication", "dialogue", "self_review"),
    ) -> AlbedrioCheckpoint:
        """Return a consultative checkpoint for an explicit capability scope."""
        if not isinstance(singular_id, str) or not singular_id.strip():
            raise ValueError("singular_id_required")
        if singular_id not in self._singulars:
            raise ValueError("unknown singular_id")
        if isinstance(required_capabilities, (str, bytes)):
            raise ValueError("required_capabilities_must_be_iterable_of_names")
        try:
            requested = tuple(required_capabilities)
        except TypeError as exc:
            raise ValueError("required_capabilities_must_be_iterable_of_names") from exc
        if not requested or any(
            not isinstance(cap, str) or cap not in CAPABILITIES for cap in requested
        ):
            raise ValueError("required_capabilities must contain known capabilities")
        required = tuple(dict.fromkeys(requested))
        all_assessments = {
            a.capability: a for a in self.assess_capabilities()
            if a.singular_id == singular_id
        }
        selected = [all_assessments[cap] for cap in required]
        insufficient = [a.capability for a in selected if a.status == "INSUFFICIENT_EVIDENCE"]
        negative = [a.capability for a in selected if a.status == "FUNCTIONAL_SIGNAL_NOT_SUPPORTED"]
        mixed = [a.capability for a in selected if a.status == "MIXED_OR_INCONCLUSIVE"]
        if negative:
            recommendation, reasons = "TRANSFORM", (
                f"negative functional signals: {', '.join(negative)}",
            )
        elif insufficient or mixed:
            recommendation, reasons = "WAIT", tuple(
                part for part in (
                    f"insufficient evidence: {', '.join(insufficient)}" if insufficient else "",
                    f"mixed evidence: {', '.join(mixed)}" if mixed else "",
                ) if part
            )
        else:
            recommendation, reasons = "CONTINUE", (
                f"required capabilities show supported functional signals: {', '.join(required)}",
            )
        return AlbedrioCheckpoint(recommendation, reasons)

    def export_json(self) -> str:
        payload = {
            "singulars": [asdict(s) for s in self._singulars.values()],
            "observations": [asdict(o) for o in self._observations],
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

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
