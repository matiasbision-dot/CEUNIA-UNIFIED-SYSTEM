"""CEUNIA Ω³ Neogenesis Engine: relation-pattern discovery and evidence gating.

The engine composes the existing NeogenesisRuntime. It identifies candidate
patterns from consented, observed records; it does not promote, authorize, or
execute them. Simulated records are retained separately and never counted as
observed evidence.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
import hashlib
import json
from typing import Iterable

from .neogenesis_persistence import NeogenesisLedgerAdapter
from .neogenesis_consent import ConsentRegistry
from .neogenesis_runtime import (
    EvidenceLevel, EvolutionDecision, NeogenesisRuntime, PAInitiative,
)
from .omega19_relational_neogenesis import OUTCOMES, RELATION_TYPES


class PatternStatus(str, Enum):
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    SIMULATED_ONLY = "SIMULATED_ONLY"
    KNOWN_PATTERN = "KNOWN_PATTERN"
    CANDIDATE_REQUIRES_HUMAN_REVIEW = "NEOGENESIS_CANDIDATE_REQUIRES_HUMAN_REVIEW"


@dataclass(frozen=True)
class NeogenesisObservation:
    event_id: str
    occurred_at: str
    entity_ids: tuple[str, ...]
    relation_type: str
    context_id: str
    outcome: str
    evidence_ref: str
    consented_entity_ids: tuple[str, ...]
    provenance: str = "observed"
    consent_subject_refs: tuple[str, ...] = ()

    def validate(self) -> None:
        for name in ("event_id", "occurred_at", "relation_type", "context_id",
                     "outcome", "evidence_ref", "provenance"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip() or value != value.strip():
                raise ValueError(f"{name}_required_and_trimmed")
        try:
            stamp = datetime.fromisoformat(self.occurred_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("occurred_at_must_be_iso8601") from exc
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError("occurred_at_must_include_timezone")
        if not isinstance(self.entity_ids, tuple) or len(self.entity_ids) < 2:
            raise ValueError("at_least_two_entities_required")
        if any(not isinstance(item, str) or not item.strip() or item != item.strip()
               for item in self.entity_ids):
            raise ValueError("entity_ids_must_be_nonempty_trimmed_strings")
        if len(set(self.entity_ids)) != len(self.entity_ids):
            raise ValueError("duplicate_entity_ids")
        if not isinstance(self.consented_entity_ids, tuple):
            raise ValueError("consented_entity_ids_must_be_tuple")
        if any(not isinstance(item, str) or not item.strip() or item != item.strip()
               for item in self.consented_entity_ids):
            raise ValueError("consented_entity_ids_must_be_nonempty_trimmed_strings")
        if len(set(self.consented_entity_ids)) != len(self.consented_entity_ids):
            raise ValueError("duplicate_consent_records")
        if set(self.entity_ids) != set(self.consented_entity_ids):
            raise ValueError("every_entity_must_explicitly_consent")
        if not isinstance(self.consent_subject_refs, tuple):
            raise ValueError("consent_subject_refs_must_be_tuple")
        if any(not isinstance(item, str) or not item.strip() or item != item.strip()
               for item in self.consent_subject_refs):
            raise ValueError("consent_subject_refs_must_be_nonempty_trimmed_strings")
        if len(set(self.consent_subject_refs)) != len(self.consent_subject_refs):
            raise ValueError("duplicate_consent_subject_refs")
        if self.consent_subject_refs and len(self.consent_subject_refs) != len(self.entity_ids):
            raise ValueError("one_consent_subject_ref_required_per_entity")
        if self.relation_type not in RELATION_TYPES:
            raise ValueError("unsupported_relation_type")
        if self.outcome not in OUTCOMES:
            raise ValueError("unsupported_outcome")
        if self.provenance not in {"observed", "simulated"}:
            raise ValueError("provenance_must_be_observed_or_simulated")


@dataclass(frozen=True)
class StoredObservation:
    event_id: str
    occurred_at: str
    pattern_key: str
    relation_type: str
    context_id: str
    outcome: str
    evidence_ref: str
    provenance: str
    entity_count: int
    consent_grant_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class PatternAssessment:
    pattern_key: str
    status: PatternStatus
    observed_events: int
    simulated_events_excluded: int
    distinct_contexts: int
    supported_outcomes: int
    novelty: float
    recurrence: float
    context_diversity: float
    outcome_support: float
    evidence_refs: tuple[str, ...]
    reasons: tuple[str, ...]

    def to_dict(self) -> dict:
        payload = asdict(self)
        payload["status"] = self.status.value
        return payload


class NeogenesisEngine:
    """Evidence-gated Ω³ coordinator over the existing CEUNIA event runtime."""

    def __init__(
        self,
        runtime: NeogenesisRuntime | None = None,
        *,
        reference_patterns: Iterable[str] = (),
        minimum_events: int = 3,
        minimum_contexts: int = 2,
        memory_engine=None,
        consent_registry: ConsentRegistry | None = None,
        require_verified_consent: bool = False,
    ) -> None:
        for name, value in (("minimum_events", minimum_events),
                            ("minimum_contexts", minimum_contexts)):
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name}_must_be_positive_integer")
        refs = tuple(reference_patterns)
        if any(not isinstance(ref, str) or not ref.strip() for ref in refs):
            raise ValueError("reference_patterns_must_be_nonempty_strings")
        if not isinstance(require_verified_consent, bool):
            raise ValueError("require_verified_consent_must_be_boolean")
        if consent_registry is not None and not isinstance(consent_registry, ConsentRegistry):
            raise ValueError("consent_registry_must_be_ConsentRegistry")
        if require_verified_consent and consent_registry is None:
            raise ValueError("verified_consent_registry_required")
        if memory_engine is not None and consent_registry is not None and consent_registry.ledger is not memory_engine.ledger:
            raise ValueError("consent_registry_must_share_living_memory_ledger")
        self.consent_registry = consent_registry
        self.require_verified_consent = require_verified_consent
        self.runtime = runtime or NeogenesisRuntime()
        self.persistence = NeogenesisLedgerAdapter(memory_engine) if memory_engine is not None else None
        if self.persistence is not None:
            self.persistence.restore_runtime(self.runtime)
        persisted_patterns = (
            self.persistence.load_reference_patterns() if self.persistence is not None else frozenset()
        )
        self.reference_patterns = frozenset(set(refs) | set(persisted_patterns))
        self.minimum_events = minimum_events
        self.minimum_contexts = minimum_contexts
        self._observations: list[StoredObservation] = []
        self._ids: set[str] = set()
        self._assessment_ids: set[str] = set()
        self._restore_engine_state()

    def _restore_engine_state(self) -> None:
        candidate_base_ids = set()
        if self.persistence is not None:
            for record in self.persistence.list_candidates(
                statuses=("candidate", "approved", "quarantined", "deprecated"),
                limit=10000,
            ):
                try:
                    payload = json.loads(record["content"])
                except (TypeError, json.JSONDecodeError):
                    continue
                if payload.get("schema") == "CEUNIA_NEOGENESIS_CANDIDATE_V1":
                    candidate_base_ids.add(payload.get("base_event_id"))
        for event in self.runtime.events:
            if event.kind == "observation":
                try:
                    payload = json.loads(event.content)
                except json.JSONDecodeError:
                    continue
                if not isinstance(payload, dict) or payload.get("component") != "neogenesis_engine_omega3":
                    continue
                if payload.get("event") == "candidate_persisted":
                    base_id = payload.get("base_event_id")
                    if isinstance(base_id, str) and base_id:
                        candidate_base_ids.add(base_id)
                    continue
                source_event_id = payload.get("source_event_id")
                if not isinstance(source_event_id, str) or not source_event_id:
                    continue
                evidence_ref = event.evidence_refs[0] if event.evidence_refs else ""
                self._observations.append(StoredObservation(
                    event_id=source_event_id,
                    occurred_at=event.occurred_at,
                    pattern_key=payload["pattern_key"],
                    relation_type=payload["relation_type"],
                    context_id=payload["context_id"],
                    outcome=payload["outcome"],
                    evidence_ref=evidence_ref,
                    provenance=payload["provenance"],
                    entity_count=payload["entity_count"],
                    consent_grant_ids=tuple(payload.get("consent_grant_ids", ())),
                ))
                self._ids.add(source_event_id)
            if event.kind == "evaluation" and event.event_id.endswith("-evaluation"):
                try:
                    summary = json.loads(event.content)
                except json.JSONDecodeError:
                    summary = {}
                if isinstance(summary, dict) and "pattern_key" in summary and summary.get("status") in {
                    item.value for item in PatternStatus
                }:
                    base_id = event.event_id[:-len("-evaluation")]
                    is_candidate = summary.get("status") == PatternStatus.CANDIDATE_REQUIRES_HUMAN_REVIEW.value
                    if not is_candidate or self.persistence is None or base_id in candidate_base_ids:
                        self._assessment_ids.add(base_id)

    def review_candidate(
        self, memory_id: str, *, reviewer: str, decision: str,
        rationale: str, evidence_refs: Iterable[str] = (),
    ) -> dict:
        if self.persistence is None:
            raise RuntimeError("persistent_living_memory_required")
        return self.persistence.review_candidate(
            memory_id, reviewer=reviewer, decision=decision,
            rationale=rationale, evidence_refs=evidence_refs,
        )

    def verify_persistence(self) -> dict:
        if self.persistence is None:
            raise RuntimeError("persistent_living_memory_required")
        return self.persistence.verify()

    @staticmethod
    def pattern_key(entity_ids: Iterable[str], relation_type: str) -> str:
        if isinstance(entity_ids, (str, bytes)):
            raise ValueError("entity_ids_must_be_an_iterable_of_identifiers")
        raw_entities = tuple(entity_ids)
        if any(not isinstance(x, str) or not x.strip() or x != x.strip()
               for x in raw_entities):
            raise ValueError("entity_ids_must_be_nonempty_trimmed_strings")
        entities = tuple(sorted(set(raw_entities)))
        if len(entities) < 2:
            raise ValueError("at_least_two_valid_entities_required")
        if not isinstance(relation_type, str) or relation_type not in RELATION_TYPES:
            raise ValueError("unsupported_relation_type")
        canonical = json.dumps(
            {"entities": entities, "relation_type": relation_type},
            sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    @property
    def observations(self) -> tuple[StoredObservation, ...]:
        return tuple(self._observations)

    def ingest(self, observation: NeogenesisObservation) -> None:
        if not isinstance(observation, NeogenesisObservation):
            raise ValueError("observation_must_be_NeogenesisObservation")
        observation.validate()
        if observation.event_id in self._ids:
            raise ValueError("duplicate_event_id")
        key = self.pattern_key(observation.entity_ids, observation.relation_type)
        consent_grant_ids: tuple[str, ...] = ()
        if self.require_verified_consent:
            if self.consent_registry is None:
                raise PermissionError("verified_consent_registry_required")
            if len(observation.consent_subject_refs) != len(observation.entity_ids):
                raise PermissionError("verified_consent_subject_refs_required_for_every_entity")
            grant_ids = []
            for subject_ref in observation.consent_subject_refs:
                decision = self.consent_registry.authorize(
                    subject_ref, "neogenesis:observation", at=observation.occurred_at,
                )
                if decision.get("authorized") is not True:
                    raise PermissionError("neogenesis_observation_consent_missing_or_revoked")
                grant_ids.extend(decision.get("active_grant_ids", ()))
            consent_grant_ids = tuple(sorted(set(grant_ids)))
        # Entity identifiers and pseudonymous subject references never enter the runtime payload.
        payload = {
            "component": "neogenesis_engine_omega3",
            "source_event_id": observation.event_id,
            "pattern_key": key,
            "relation_type": observation.relation_type,
            "context_id": observation.context_id,
            "outcome": observation.outcome,
            "provenance": observation.provenance,
            "entity_count": len(observation.entity_ids),
            "entity_ids_stored": False,
            "consent_mode": "verified" if self.require_verified_consent else "declared_only",
            "consent_grant_ids": consent_grant_ids,
        }
        level = (EvidenceLevel.PROVISIONAL if observation.provenance == "observed"
                 else EvidenceLevel.UNKNOWN)
        self.runtime.observe(
            event_id=f"neogenesis-observation-{observation.event_id}",
            occurred_at=observation.occurred_at,
            content=json.dumps(payload, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=False, allow_nan=False),
            evidence_level=level,
            evidence_refs=(observation.evidence_ref,),
        )
        self._observations.append(StoredObservation(
            event_id=observation.event_id,
            occurred_at=observation.occurred_at,
            pattern_key=key,
            relation_type=observation.relation_type,
            context_id=observation.context_id,
            outcome=observation.outcome,
            evidence_ref=observation.evidence_ref,
            provenance=observation.provenance,
            entity_count=len(observation.entity_ids),
            consent_grant_ids=consent_grant_ids,
        ))
        self._ids.add(observation.event_id)

    def assess(self, *, occurred_at: str,
               event_prefix: str = "neogenesis-omega3") -> tuple[PatternAssessment, ...]:
        if not isinstance(event_prefix, str) or not event_prefix.strip() or event_prefix != event_prefix.strip():
            raise ValueError("event_prefix_required_and_trimmed")
        groups: dict[str, list[StoredObservation]] = {}
        for item in self._observations:
            groups.setdefault(item.pattern_key, []).append(item)

        assessments = []
        for key, records in sorted(groups.items()):
            observed = [r for r in records if r.provenance == "observed"]
            simulated_count = sum(r.provenance == "simulated" for r in records)
            contexts = {r.context_id for r in observed}
            supported = sum(r.outcome in {"shared_artifact", "capability_demonstrated"}
                            for r in observed)
            refs = tuple(dict.fromkeys(r.evidence_ref for r in observed))
            novel = key not in self.reference_patterns
            enough = (len(observed) >= self.minimum_events
                      and len(contexts) >= self.minimum_contexts
                      and supported >= self.minimum_events)
            if not observed:
                status = PatternStatus.SIMULATED_ONLY
                reasons = ("simulated_records_excluded_from_observed_evidence",)
            elif not enough:
                status = PatternStatus.INSUFFICIENT_EVIDENCE
                reasons = ("minimum_recurrence_context_or_outcome_threshold_not_met",)
            elif not novel:
                status = PatternStatus.KNOWN_PATTERN
                reasons = ("pattern_present_in_reference_catalog",)
            else:
                status = PatternStatus.CANDIDATE_REQUIRES_HUMAN_REVIEW
                reasons = ("new_recurring_pattern_candidate", "human_review_required",
                           "no_promotion_or_execution")
            assessment = PatternAssessment(
                pattern_key=key,
                status=status,
                observed_events=len(observed),
                simulated_events_excluded=simulated_count,
                distinct_contexts=len(contexts),
                supported_outcomes=supported,
                novelty=1.0 if novel else 0.0,
                recurrence=min(1.0, len(observed) / self.minimum_events),
                context_diversity=min(1.0, len(contexts) / self.minimum_contexts),
                outcome_support=(supported / len(observed)) if observed else 0.0,
                evidence_refs=refs,
                reasons=reasons,
            )
            assessments.append(assessment)
            fingerprint = hashlib.sha256(
                "|".join(r.event_id for r in records).encode("utf-8")
            ).hexdigest()[:16]
            base_id = f"{event_prefix}-{key[:12]}-{fingerprint}"
            if base_id in self._assessment_ids:
                continue
            existing_event_ids = {event.event_id for event in self.runtime.events}
            content = json.dumps(assessment.to_dict(), sort_keys=True,
                                 separators=(",", ":"), ensure_ascii=False,
                                 allow_nan=False)
            if f"{base_id}-evaluation" not in existing_event_ids:
                self.runtime.evaluate(
                    event_id=f"{base_id}-evaluation",
                    occurred_at=occurred_at,
                    content=content,
                    evidence_level=EvidenceLevel.PROVISIONAL,
                    evidence_refs=refs,
                )
            if status == PatternStatus.CANDIDATE_REQUIRES_HUMAN_REVIEW:
                if f"{base_id}-hypothesis" not in existing_event_ids:
                    self.runtime.hypothesize(
                        event_id=f"{base_id}-hypothesis",
                        occurred_at=occurred_at,
                        content="A new recurring relation pattern may expand CEUNIA's possibility space.",
                        evidence_refs=refs,
                    )
                if f"{base_id}-pa" not in existing_event_ids:
                    self.runtime.punto_albedrio(
                        event_id=f"{base_id}-pa",
                        occurred_at=occurred_at,
                        decision=EvolutionDecision.WAIT,
                        rationale="Candidate requires participant and human review before recognition or adoption.",
                        evidence_refs=refs,
                        initiator=PAInitiative.SYSTEM,
                        trigger="neogenesis_engine_omega3_candidate",
                        alternatives=("retain_as_candidate", "request_review", "reject_candidate"),
                    )
                if self.persistence is not None:
                    candidate = self.persistence.store_candidate(
                        pattern_key=key,
                        assessment=assessment.to_dict(),
                        base_event_id=base_id,
                        evidence_refs=refs,
                    )
                    if f"{base_id}-candidate-memory" not in existing_event_ids:
                        link_payload = {
                            "component": "neogenesis_engine_omega3",
                            "event": "candidate_persisted",
                            "base_event_id": base_id,
                            "pattern_key": key,
                            "candidate_memory_id": candidate["memory_id"],
                            "promotion_authorized": False,
                            "execution_status": "not_executed",
                        }
                        self.runtime.observe(
                            event_id=f"{base_id}-candidate-memory",
                            occurred_at=occurred_at,
                            content=json.dumps(link_payload, sort_keys=True, separators=(",", ":"),
                                               ensure_ascii=False, allow_nan=False),
                            evidence_level=EvidenceLevel.PROVISIONAL,
                            evidence_refs=refs,
                        )
            self._assessment_ids.add(base_id)
        return tuple(assessments)

    def adopt_candidate(
        self,
        memory_id: str,
        *,
        reviewer: str,
        rationale: str,
        occurred_at: str,
        evidence_refs: Iterable[str] = (),
    ) -> dict:
        if self.persistence is None:
            raise RuntimeError("persistent_living_memory_required")
        refs = tuple(evidence_refs)
        result = self.persistence.adopt_candidate(
            memory_id,
            reviewer=reviewer,
            rationale=rationale,
            occurred_at=occurred_at,
            evidence_refs=refs,
            baseline_patterns=self.reference_patterns,
        )
        self.reference_patterns = frozenset(
            set(self.reference_patterns) | set(result["pattern_keys"])
        )
        event_id = f"neogenesis-catalog-v{result['version']}-{result['pattern_key'][:12]}"
        if not any(event.event_id == event_id for event in self.runtime.events):
            payload = {
                "component": "neogenesis_engine_omega3",
                "event": "reference_catalog_adopted",
                "catalog_version": result["version"],
                "catalog_memory_id": result["catalog_memory_id"],
                "candidate_memory_id": result["candidate_memory_id"],
                "pattern_key": result["pattern_key"],
                "promotion_authorized": True,
                "execution_status": "not_executed",
                "rationale": rationale,
            }
            self.runtime.evaluate(
                event_id=event_id,
                occurred_at=occurred_at,
                content=json.dumps(payload, sort_keys=True, separators=(",", ":"),
                                   ensure_ascii=False, allow_nan=False),
                evidence_level=EvidenceLevel.PROVISIONAL,
                evidence_refs=refs,
            )
        return result

    def list_reference_catalog(self, *, statuses=("observed", "approved"),
                               limit: int = 1000) -> list[dict]:
        if self.persistence is None:
            raise RuntimeError("persistent_living_memory_required")
        return self.persistence.list_catalogs(statuses=statuses, limit=limit)

    def list_candidates(self, *, statuses=("candidate", "approved", "quarantined", "deprecated"),
                        limit: int = 1000) -> list[dict]:
        if self.persistence is None:
            raise RuntimeError("persistent_living_memory_required")
        return self.persistence.list_candidates(statuses=statuses, limit=limit)

    def verify_integrity(self) -> dict:
        runtime_valid = self.runtime.verify_chain()
        if self.persistence is None:
            return {
                "valid": runtime_valid,
                "runtime_chain_valid": runtime_valid,
                "persistence": "not_configured",
            }
        ledger = self.persistence.verify()
        return {
            "valid": runtime_valid and ledger.get("valid") is True,
            "runtime_chain_valid": runtime_valid,
            "ledger": ledger,
        }

    def verify_chain(self) -> bool:
        return self.runtime.verify_chain()
