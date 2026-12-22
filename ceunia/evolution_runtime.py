"""CEUNIA Evolution Runtime: governed routing, Punto Albedrío and CER composition."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json, math, uuid
from typing import Any, Mapping, Protocol, Sequence
from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.approval_replay_store import SQLiteApprovalReplayStore
from ceunia.runtime_recovery_store import SQLiteRuntimeRecoveryStore
from ceunia.signed_approval import (
    ApprovalExpectation, SignedApprovalClaim, SignatureVerifier, verify_signed_approval,
)

def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field}_must_be_timezone_aware")
    return value.astimezone(timezone.utc)

def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def _digest(value: Any) -> str:
    return sha256(_canonical(value).encode("utf-8")).hexdigest()

def _task_context_digest(task: "EvolutionTask") -> str:
    """Bind approval to the complete task envelope, not only its payload."""
    return _digest({
        "task_id":task.task_id,
        "capability":task.capability,
        "requested_by":task.requested_by,
        "required_scope":task.required_scope,
        "resource":task.resource,
        "max_cost_usd":task.max_cost_usd,
        "max_latency_ms":task.max_latency_ms,
        "payload":dict(task.payload),
    })

@dataclass(frozen=True)
class EvolutionTask:
    task_id: str
    capability: str
    payload: Mapping[str, Any]
    requested_by: str
    required_scope: str = "provider:invoke"
    resource: str | None = None
    max_cost_usd: float | None = None
    max_latency_ms: int | None = None
    def validate(self) -> None:
        if not all(isinstance(v, str) and v.strip() for v in (self.task_id,self.capability,self.requested_by,self.required_scope)):
            raise ValueError("task_identifiers_and_scope_required")
        if not isinstance(self.payload, Mapping): raise ValueError("task_payload_must_be_object")
        _canonical(dict(self.payload))
        if self.resource is not None and (
            not isinstance(self.resource,str) or not self.resource.strip()
        ):
            raise ValueError("resource_must_be_nonempty_text")
        if self.max_cost_usd is not None and (
            isinstance(self.max_cost_usd,bool) or not isinstance(self.max_cost_usd,(int,float))
            or not math.isfinite(float(self.max_cost_usd)) or float(self.max_cost_usd)<0
        ):
            raise ValueError("max_cost_must_be_finite_nonnegative")
        if self.max_latency_ms is not None and (
            isinstance(self.max_latency_ms,bool) or not isinstance(self.max_latency_ms,int)
            or self.max_latency_ms<0
        ):
            raise ValueError("max_latency_must_be_nonnegative")

@dataclass(frozen=True)
class ProviderEstimate:
    cost_usd: float
    latency_ms: int

@dataclass(frozen=True)
class ProviderReservation:
    reservation_id: str
    provider_id: str
    max_cost_usd: float
    max_latency_ms: int
    deadline_at: datetime
    hard_enforced: bool

@dataclass(frozen=True)
class ProviderOutput:
    provider_id: str
    model_id: str
    output: Mapping[str, Any]
    cost_usd: float
    latency_ms: int

class ProviderAdapter(Protocol):
    """Adapter contract requiring enforceable budget reservation before invocation."""
    provider_id: str
    def capabilities(self) -> Sequence[str]: ...
    def estimate(self, task: EvolutionTask) -> ProviderEstimate: ...
    def reserve(self, task: EvolutionTask, *, max_cost_usd: float,
                max_latency_ms: int, deadline_at: datetime) -> ProviderReservation: ...
    def invoke_reserved(self, task: EvolutionTask,
                        reservation: ProviderReservation) -> ProviderOutput: ...
    def reserve_idempotent(self, task: EvolutionTask, *, max_cost_usd: float,
                           max_latency_ms: int, deadline_at: datetime,
                           idempotency_key: str) -> ProviderReservation: ...
    def invoke_reserved_idempotent(self, task: EvolutionTask,
                                   reservation: ProviderReservation,
                                   *, idempotency_key: str) -> ProviderOutput: ...

@dataclass(frozen=True)
class CandidateAssessment:
    provider_id: str
    eligible: bool
    reason: str
    estimated_cost_usd: float | None
    estimated_latency_ms: int | None

@dataclass(frozen=True)
class PuntoAlbedrioRecommendation:
    recommendation_id: str
    task_id: str
    action: str
    selected_provider: str | None
    rationale: str
    is_authorization: bool = False
    is_execution: bool = False

@dataclass(frozen=True)
class EvolutionPlan:
    task_id: str
    payload_sha256: str
    selected_provider: str | None
    assessments: tuple[CandidateAssessment, ...]
    punto_albedrio: PuntoAlbedrioRecommendation
    status: str
    memory_ids: tuple[str, ...] = ()
    task_context_sha256: str = ""

@dataclass(frozen=True)
class HumanApproval:
    approval_id: str
    principal: str
    task_id: str
    provider_id: str
    scope: str
    expires_at: datetime

@dataclass(frozen=True)
class EvolutionResult:
    task_id: str
    status: str
    provider_id: str | None
    model_id: str | None
    output: Mapping[str, Any] | None
    cer_event_ids: tuple[str, ...]
    output_sha256: str | None
    reason: str

class EvolutionRuntime:
    """Reference runtime with an opt-in signed-approval + durable replay path.

    The legacy HumanApproval path is retained for isolated tests/local demos only.
    Deployments must set require_signed_approvals=True.
    """
    def __init__(self, memory: VerifiableMemory, adapters: Sequence[ProviderAdapter],
                 memory_engine: LivingMemoryEngine | None = None, *,
                 require_signed_approvals: bool = False,
                 approval_verifier: SignatureVerifier | None = None,
                 approval_replay_store: SQLiteApprovalReplayStore | None = None,
                 execution_recovery_store: SQLiteRuntimeRecoveryStore | None = None,
                 approval_issuer: str | None = None,
                 approval_controller: str | None = None):
        self.memory=memory
        self.memory_engine=memory_engine or LivingMemoryEngine(memory)
        self.adapters={a.provider_id:a for a in adapters}
        if len(self.adapters)!=len(adapters): raise ValueError("provider_ids_must_be_unique")
        self.require_signed_approvals=require_signed_approvals
        self.approval_verifier=approval_verifier
        self.approval_replay_store=approval_replay_store
        self.execution_recovery_store=execution_recovery_store
        self.approval_issuer=approval_issuer
        self.approval_controller=approval_controller
        if require_signed_approvals and (
            not callable(approval_verifier) or approval_replay_store is None
            or execution_recovery_store is None
            or not isinstance(approval_issuer,str) or not approval_issuer.strip()
            or not isinstance(approval_controller,str) or not approval_controller.strip()
        ):
            raise ValueError("signed_approval_verifier_replay_store_recovery_journal_issuer_controller_required")
        if not require_signed_approvals and any(
            value is not None for value in
            (approval_verifier,approval_replay_store,execution_recovery_store,
             approval_issuer,approval_controller)
        ):
            raise ValueError("signed_approval_dependencies_require_secure_mode")
        self._plans: dict[str,EvolutionPlan]={}
        self._used_approval_ids: set[str]=set()
        self._consumed_task_ids: set[str]=set()

    def _append(self, task_id: str, event_type: str, payload: Mapping[str,Any]) -> Mapping[str,Any]:
        return self.memory.append(f"{task_id}:{uuid.uuid4()}",event_type,dict(payload))

    def plan(self, task: EvolutionTask) -> EvolutionPlan:
        task.validate()
        if task.task_id in self._plans: raise ValueError("task_id_already_planned")
        payload_hash=_digest(dict(task.payload))
        task_context_hash=_task_context_digest(task)
        self._append(task.task_id,"TASK_OBSERVED",{
            "task_id":task.task_id,"requested_by":task.requested_by,
            "capability":task.capability,"payload_sha256":payload_hash,
            "task_context_sha256":task_context_hash,"payload_stored":False})
        recalled = self.memory_engine.retrieve(task.capability, limit=5)
        recalled_ids = tuple(item["memory_id"] for item in recalled)
        assessments=[]
        for provider_id,adapter in sorted(self.adapters.items()):
            if task.capability not in adapter.capabilities():
                assessments.append(CandidateAssessment(provider_id,False,"capability_not_supported",None,None)); continue
            try:
                estimate=adapter.estimate(task); cost=float(estimate.cost_usd); latency=int(estimate.latency_ms)
                if not math.isfinite(cost) or cost<0 or latency<0: raise ValueError("invalid_estimate")
            except Exception:
                assessments.append(CandidateAssessment(provider_id,False,"estimate_unavailable_or_invalid",None,None)); continue
            if task.max_cost_usd is not None and cost>float(task.max_cost_usd):
                eligible,reason=False,"cost_limit_exceeded"
            elif task.max_latency_ms is not None and latency>int(task.max_latency_ms):
                eligible,reason=False,"latency_limit_exceeded"
            else: eligible,reason=True,"eligible"
            assessments.append(CandidateAssessment(provider_id,eligible,reason,cost,latency))
        eligible=sorted((a for a in assessments if a.eligible),
                        key=lambda a:(a.estimated_cost_usd,a.estimated_latency_ms,a.provider_id))
        selected=eligible[0].provider_id if eligible else None
        recommendation=PuntoAlbedrioRecommendation(
            str(uuid.uuid4()),task.task_id,"REVIEW_CANDIDATE" if selected else "ABSTAIN",
            selected,"lowest estimated cost then latency; human review required" if selected
            else "no provider passed capability, estimate and policy gates")
        self._append(task.task_id,"ROUTE_ASSESSED",{
            "task_id":task.task_id,"payload_sha256":payload_hash,
            "task_context_sha256":task_context_hash,
            "assessments":[{"provider_id":a.provider_id,"eligible":a.eligible,"reason":a.reason,
            "estimated_cost_usd":a.estimated_cost_usd,"estimated_latency_ms":a.estimated_latency_ms} for a in assessments],
            "selected_provider":selected,"recalled_memory_ids":list(recalled_ids),
            "recalled_memory_hashes":[item.get("event_hash") for item in recalled if item.get("event_hash")]})
        self._append(task.task_id,"PUNTO_ALBEDRIO_RECOMMENDATION",{
            "recommendation_id":recommendation.recommendation_id,"action":recommendation.action,
            "selected_provider":selected,"rationale":recommendation.rationale,
            "is_authorization":False,"is_execution":False})
        plan=EvolutionPlan(task.task_id,payload_hash,selected,tuple(assessments),recommendation,
                           "AWAITING_HUMAN_APPROVAL" if selected else "ABSTAINED",
                           recalled_ids,task_context_hash)
        self._plans[task.task_id]=plan
        return plan

    def execute(self, task: EvolutionTask, plan: EvolutionPlan,
                approval: HumanApproval | SignedApprovalClaim | None) -> EvolutionResult:
        task.validate()
        if self._plans.get(task.task_id)!=plan or plan.task_id!=task.task_id:
            raise PermissionError("plan_not_created_by_this_runtime")
        if plan.status!="AWAITING_HUMAN_APPROVAL" or not plan.selected_provider:
            raise PermissionError("plan_not_eligible_for_execution")
        if not self.require_signed_approvals and task.task_id in self._consumed_task_ids:
            raise PermissionError("task_execution_already_consumed")
        if _digest(dict(task.payload)) != plan.payload_sha256:
            raise PermissionError("task_payload_changed_after_planning")
        if _task_context_digest(task) != plan.task_context_sha256:
            raise PermissionError("task_context_changed_after_planning")
        if approval is None:
            self._append(task.task_id,"EXECUTION_NOT_AUTHORIZED",{"task_id":task.task_id,"reason":"explicit_approval_missing"})
            return EvolutionResult(task.task_id,"AWAITING_HUMAN_APPROVAL",None,None,None,(),None,"explicit_human_approval_required")
        adapter=self.adapters.get(plan.selected_provider)
        if adapter is None or task.capability not in adapter.capabilities():
            raise PermissionError("selected_provider_no_longer_available")
        if self.require_signed_approvals and (
            not callable(getattr(adapter,"reserve_idempotent",None))
            or not callable(getattr(adapter,"invoke_reserved_idempotent",None))
        ):
            raise PermissionError("provider_idempotency_contract_required")

        if self.require_signed_approvals:
            if not isinstance(approval,SignedApprovalClaim):
                self._append(task.task_id,"EXECUTION_REJECTED",{
                    "task_id":task.task_id,"reason":"signed_approval_claim_required"})
                raise PermissionError("signed_approval_claim_required")
            if task.resource is None:
                raise PermissionError("signed_approval_resource_required")
            expectation=ApprovalExpectation(
                issuer=self.approval_issuer,
                controller=self.approval_controller,
                principal=task.requested_by,
                task_id=task.task_id,
                provider_id=plan.selected_provider,
                capability=task.capability,
                resource=task.resource,
                scope=task.required_scope,
                task_digest=plan.task_context_sha256,
            )
            try:
                claim_fingerprint=verify_signed_approval(
                    approval,expected=expectation,verifier=self.approval_verifier
                )
                expiry=_utc(datetime.fromisoformat(
                    approval.expires_at.replace("Z","+00:00")
                ),"approval_expires_at")
                receipt=self.approval_replay_store.consume(
                    approval_id=approval.approval_id,
                    task_id=approval.task_id,
                    principal=approval.principal,
                    provider_id=approval.provider_id,
                    scope=approval.scope,
                    expires_at=expiry,
                )
            except Exception as exc:
                self._append(task.task_id,"EXECUTION_REJECTED",{
                    "task_id":task.task_id,"approval_id":getattr(approval,"approval_id",None),
                    "reason":type(exc).__name__})
                raise PermissionError("signed_approval_verification_or_replay_rejected") from exc
            approval_id=approval.approval_id
            approval_principal=approval.principal
            approval_provider=approval.provider_id
            approval_scope=approval.scope
            approval_fingerprint=claim_fingerprint
            replay_consumed_at=receipt["consumed_at"]
            try:
                self.execution_recovery_store.create_authorized(
                    task_id=task.task_id,
                    task_context_sha256=plan.task_context_sha256,
                    approval_id=approval_id,
                    provider_id=approval_provider,
                    metadata={"principal":approval_principal,"scope":approval_scope,
                              "signed_claim_fingerprint":approval_fingerprint,
                              "replay_consumed_at":replay_consumed_at})
            except Exception as exc:
                self._append(task.task_id,"RECOVERY_JOURNAL_REJECTED",{
                    "task_id":task.task_id,"reason":type(exc).__name__})
                raise PermissionError("durable_execution_journal_registration_failed") from exc
        else:
            if not isinstance(approval,HumanApproval):
                raise PermissionError("legacy_human_approval_required")
            expiry=_utc(approval.expires_at,"approval_expires_at")
            if (approval.principal!=task.requested_by or approval.task_id!=task.task_id
                or approval.provider_id!=plan.selected_provider or approval.scope!=task.required_scope
                or datetime.now(timezone.utc)>=expiry or not approval.approval_id.strip()
                or approval.approval_id in self._used_approval_ids):
                self._append(task.task_id,"EXECUTION_REJECTED",{
                    "task_id":task.task_id,"approval_id":approval.approval_id,
                    "reason":"approval_scope_principal_provider_or_expiry_mismatch"})
                raise PermissionError("approval_scope_principal_provider_or_expiry_mismatch")
            self._used_approval_ids.add(approval.approval_id)
            self._consumed_task_ids.add(task.task_id)
            approval_id=approval.approval_id
            approval_principal=approval.principal
            approval_provider=approval.provider_id
            approval_scope=approval.scope
            approval_fingerprint=None
            replay_consumed_at=None

        self._append(task.task_id,"EXECUTION_AUTHORIZED",{
            "task_id":task.task_id,"approval_id":approval_id,
            "principal":approval_principal,"provider_id":approval_provider,
            "scope":approval_scope,"expires_at":expiry.isoformat(),
            "signed_claim_fingerprint":approval_fingerprint,
            "durable_replay_consumed":self.require_signed_approvals,
            "replay_consumed_at":replay_consumed_at,
            "task_context_sha256":plan.task_context_sha256})
        # Estimated limits are not hard controls. Refuse external dispatch unless
        # the adapter can reserve and enforce both a cost cap and a deadline.
        if task.max_cost_usd is None or task.max_latency_ms is None:
            if self.require_signed_approvals:
                self.execution_recovery_store.transition(
                    task.task_id,expected_state="AUTHORIZED",new_state="FAILED_PRE_DISPATCH",
                    metadata={"reason":"explicit_cost_and_latency_caps_required",
                              "provider_dispatch_started":False})
            self._append(task.task_id,"PROVIDER_BUDGET_REJECTED",{
                "task_id":task.task_id,"provider_id":adapter.provider_id,
                "reason":"explicit_cost_and_latency_caps_required"})
            raise PermissionError("provider_hard_budget_limits_required")
        deadline_at=datetime.now(timezone.utc)+timedelta(milliseconds=task.max_latency_ms)
        reservation_key=_digest({"purpose":"ceunia-provider-reservation","task_id":task.task_id,
                                 "task_context_sha256":plan.task_context_sha256})
        invocation_key=_digest({"purpose":"ceunia-provider-invocation","task_id":task.task_id,
                                "task_context_sha256":plan.task_context_sha256})
        if self.require_signed_approvals:
            self.execution_recovery_store.transition(
                task.task_id,expected_state="AUTHORIZED",new_state="RESERVATION_INTENT",
                metadata={"provider_id":adapter.provider_id,"deadline_at":deadline_at.isoformat(),
                          "reservation_idempotency_key":reservation_key,
                          "invocation_idempotency_key":invocation_key})
        try:
            reserve=getattr(adapter,"reserve",None)
            invoke_reserved=getattr(adapter,"invoke_reserved",None)
            if self.require_signed_approvals:
                reserve=getattr(adapter,"reserve_idempotent",None)
                invoke_reserved=getattr(adapter,"invoke_reserved_idempotent",None)
            if not callable(reserve) or not callable(invoke_reserved):
                raise PermissionError("provider_hard_budget_and_idempotency_contract_unavailable")
            if self.require_signed_approvals:
                reservation=reserve(task,max_cost_usd=float(task.max_cost_usd),
                                    max_latency_ms=int(task.max_latency_ms),deadline_at=deadline_at,
                                    idempotency_key=reservation_key)
            else:
                reservation=reserve(task,max_cost_usd=float(task.max_cost_usd),
                                    max_latency_ms=int(task.max_latency_ms),deadline_at=deadline_at)
            if (not isinstance(reservation,ProviderReservation)
                or reservation.provider_id!=adapter.provider_id
                or not isinstance(reservation.reservation_id,str) or not reservation.reservation_id.strip()
                or reservation.hard_enforced is not True
                or isinstance(reservation.max_cost_usd,bool)
                or not isinstance(reservation.max_cost_usd,(int,float))
                or not math.isfinite(float(reservation.max_cost_usd))
                or float(reservation.max_cost_usd)!=float(task.max_cost_usd)
                or isinstance(reservation.max_latency_ms,bool)
                or not isinstance(reservation.max_latency_ms,int)
                or reservation.max_latency_ms!=task.max_latency_ms
                or _utc(reservation.deadline_at,"reservation_deadline")!=deadline_at):
                raise PermissionError("provider_hard_budget_reservation_invalid")
            if datetime.now(timezone.utc)>=deadline_at:
                raise PermissionError("provider_budget_deadline_elapsed")
            if self.require_signed_approvals:
                self.execution_recovery_store.transition(
                    task.task_id,expected_state="RESERVATION_INTENT",new_state="RESERVED",
                    metadata={"reservation_id":reservation.reservation_id,
                              "reservation_idempotency_key":reservation_key,
                              "max_cost_usd":reservation.max_cost_usd,
                              "max_latency_ms":reservation.max_latency_ms,
                              "deadline_at":deadline_at.isoformat()})
            self._append(task.task_id,"PROVIDER_BUDGET_RESERVED",{
                "task_id":task.task_id,"provider_id":adapter.provider_id,
                "reservation_id":reservation.reservation_id,
                "max_cost_usd":reservation.max_cost_usd,
                "max_latency_ms":reservation.max_latency_ms,
                "deadline_at":deadline_at.isoformat(),"hard_enforced":True})
            if self.require_signed_approvals:
                self.execution_recovery_store.transition(
                    task.task_id,expected_state="RESERVED",new_state="DISPATCH_INTENT",
                    metadata={"reservation_id":reservation.reservation_id,
                              "invocation_idempotency_key":invocation_key,
                              "dispatch_intent_at":datetime.now(timezone.utc).isoformat(),
                              "automatic_retry":False})
            if self.require_signed_approvals:
                result=invoke_reserved(task,reservation,idempotency_key=invocation_key)
            else:
                result=invoke_reserved(task,reservation)
            if result.provider_id!=adapter.provider_id: raise ValueError("provider_identity_mismatch")
            if not isinstance(result.output,Mapping): raise ValueError("provider_output_must_be_object")
            output_hash=_digest(dict(result.output))
            actual_cost=float(result.cost_usd)
            actual_latency=int(result.latency_ms)
            if not math.isfinite(actual_cost) or actual_cost<0 or actual_latency<0:
                raise ValueError("provider_usage_metadata_invalid")
        except Exception as exc:
            if self.require_signed_approvals:
                journal=self.execution_recovery_store.get(task.task_id)
                if journal and journal["state"]=="DISPATCH_INTENT":
                    self.execution_recovery_store.transition(
                        task.task_id,expected_state="DISPATCH_INTENT",new_state="OUTCOME_UNKNOWN",
                        metadata={"error_type":type(exc).__name__,"automatic_retry":False})
                elif journal and journal["state"] == "AUTHORIZED":
                    self.execution_recovery_store.transition(
                        task.task_id,expected_state="AUTHORIZED",new_state="FAILED_PRE_DISPATCH",
                        metadata={"error_type":type(exc).__name__,"provider_dispatch_started":False})
                elif journal and journal["state"] == "RESERVATION_INTENT":
                    # The reservation request may have reached the provider even
                    # when the response was lost. Never label this a safe local
                    # failure or issue a fresh reservation automatically.
                    self.execution_recovery_store.transition(
                        task.task_id,expected_state="RESERVATION_INTENT",new_state="OUTCOME_UNKNOWN",
                        metadata={"error_type":type(exc).__name__,
                                  "uncertain_external_operation":"provider_reservation",
                                  "reservation_idempotency_key":reservation_key,
                                  "automatic_retry":False})
                elif journal and journal["state"] == "RESERVED":
                    self.execution_recovery_store.transition(
                        task.task_id,expected_state="RESERVED",new_state="OUTCOME_UNKNOWN",
                        metadata={"error_type":type(exc).__name__,
                                  "uncertain_external_operation":"reservation_cleanup_or_dispatch_boundary",
                                  "reservation_id":journal["metadata"].get("reservation_id"),
                                  "automatic_retry":False})
            event=self._append(task.task_id,"EXECUTION_FAILED",{
                "task_id":task.task_id,"provider_id":adapter.provider_id,"error_type":type(exc).__name__})
            return EvolutionResult(task.task_id,"FAILED",adapter.provider_id,None,None,
                                   (event["event_id"],),None,"provider_invocation_failed")

        if self.require_signed_approvals:
            self.execution_recovery_store.transition(
                task.task_id,expected_state="DISPATCH_INTENT",new_state="COMPLETED",
                metadata={"model_id":result.model_id,"output_sha256":output_hash,
                          "actual_cost_usd":actual_cost,"actual_latency_ms":actual_latency})
        exceeded=[]
        if task.max_cost_usd is not None and actual_cost>float(task.max_cost_usd):
            exceeded.append("cost")
        if task.max_latency_ms is not None and actual_latency>int(task.max_latency_ms):
            exceeded.append("latency")
        if exceeded:
            event=self._append(task.task_id,"EXECUTION_LIMIT_EXCEEDED",{
                "task_id":task.task_id,"provider_id":result.provider_id,"model_id":result.model_id,
                "output_sha256":output_hash,"actual_cost_usd":actual_cost,
                "actual_latency_ms":actual_latency,"exceeded_limits":exceeded,
                "payload_sha256":plan.payload_sha256,
                "task_context_sha256":plan.task_context_sha256,
                "note":"Invocation already completed; provider-side hard limits are required to prevent overruns."})
            self.memory_engine.store(
                content=f"Execution exceeded declared {' and '.join(exceeded)} limit(s) for capability {task.capability}",
                memory_type="episode", source="CEUNIA Evolution Runtime", confidence=1.0,
                tags=("runtime", task.capability, "execution-limit-breach"),
                evidence_refs=(event["event_id"],), context=f"task_id={task.task_id}")
            return EvolutionResult(task.task_id,"COMPLETED_WITH_LIMIT_BREACH",
                result.provider_id,result.model_id,dict(result.output),(event["event_id"],),
                output_hash,"provider invocation completed; actual usage exceeded declared limit(s)")

        event=self._append(task.task_id,"EXECUTION_COMPLETED",{
            "task_id":task.task_id,"provider_id":result.provider_id,"model_id":result.model_id,
            "output_sha256":output_hash,"cost_usd":actual_cost,
            "latency_ms":actual_latency,"payload_sha256":plan.payload_sha256,
            "task_context_sha256":plan.task_context_sha256})
        self.memory_engine.store(
            content=f"Execution completed for capability {task.capability}; output hash {output_hash}",
            memory_type="episode", source="CEUNIA Evolution Runtime", confidence=1.0,
            tags=("runtime", task.capability, "execution-completed"),
            evidence_refs=(event["event_id"],), context=f"task_id={task.task_id}")
        return EvolutionResult(task.task_id,"COMPLETED",result.provider_id,result.model_id,
            dict(result.output),(event["event_id"],),output_hash,
            "explicit approval checked; result recorded as metadata and hash")

    def verify_evidence(self) -> Mapping[str,Any]:
        return self.memory.verify()
