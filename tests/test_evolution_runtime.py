import os, tempfile, unittest
import base64, hashlib
from datetime import datetime, timedelta, timezone
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from ceunia.evolution_runtime import EvolutionRuntime, EvolutionTask, HumanApproval, ProviderEstimate, ProviderOutput, ProviderReservation
from ceunia.approval_replay_store import SQLiteApprovalReplayStore
from ceunia.runtime_recovery_store import SQLiteRuntimeRecoveryStore
from ceunia.ed25519_key_registry import Ed25519KeyRegistryVerifier, TrustedEd25519Key
from ceunia.signed_approval import SignedApprovalClaim
from ceunia.omega12_verifiable_memory import VerifiableMemory

class FakeProvider:
    def __init__(self, provider_id, cost, latency, supported=("summarize",)):
        self.provider_id,self.cost,self.latency,self.supported=provider_id,cost,latency,supported
        self.calls=0
        self.reservation_calls=0
        self.idempotency_keys=[]
    def capabilities(self): return self.supported
    def estimate(self, task): return ProviderEstimate(self.cost,self.latency)
    def reserve(self, task, *, max_cost_usd, max_latency_ms, deadline_at):
        self.reservation_calls+=1
        return ProviderReservation(
            reservation_id=f"reservation-{self.provider_id}",
            provider_id=self.provider_id,
            max_cost_usd=max_cost_usd,
            max_latency_ms=max_latency_ms,
            deadline_at=deadline_at,
            hard_enforced=True,
        )
    def invoke_reserved(self, task, reservation):
        return self.invoke(task)
    def reserve_idempotent(self, task, *, max_cost_usd, max_latency_ms,
                           deadline_at, idempotency_key):
        self.idempotency_keys.append(("reserve",idempotency_key))
        return self.reserve(task,max_cost_usd=max_cost_usd,
                            max_latency_ms=max_latency_ms,deadline_at=deadline_at)
    def invoke_reserved_idempotent(self, task, reservation, *, idempotency_key):
        self.idempotency_keys.append(("invoke",idempotency_key))
        return self.invoke_reserved(task,reservation)
    def invoke(self, task):
        self.calls+=1
        return ProviderOutput(self.provider_id,"fake-model",{"answer":str(task.payload["question"]).upper()},self.cost,self.latency)

class OverrunProvider(FakeProvider):
    def invoke(self, task):
        self.calls+=1
        return ProviderOutput(self.provider_id,"fake-model",{"answer":"done"},.25,250)

class EvolutionRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=os.path.join(self.tmp.name,"ceunia.sqlite3")
        self.memory=VerifiableMemory(self.path)
        self.fast,self.cheap=FakeProvider("provider-fast",.02,80),FakeProvider("provider-cheap",.01,120)
        self.runtime=EvolutionRuntime(self.memory,[self.fast,self.cheap])
        self.task=EvolutionTask("task-001","summarize",{"question":"ceunia"},"human-operator",max_cost_usd=.10,max_latency_ms=200)
    def tearDown(self):
        self.memory.close(); self.tmp.cleanup()
    def test_boolean_budget_values_are_rejected(self):
        with self.assertRaisesRegex(ValueError,"max_cost_must_be_finite_nonnegative"):
            EvolutionTask("task-bool-cost","summarize",{},"human",max_cost_usd=True).validate()
        with self.assertRaisesRegex(ValueError,"max_latency_must_be_nonnegative"):
            EvolutionTask("task-bool-latency","summarize",{},"human",max_latency_ms=True).validate()

    def test_plan_is_consultative_and_does_not_invoke(self):
        p=self.runtime.plan(self.task)
        self.assertEqual(p.selected_provider,"provider-cheap")
        self.assertEqual(p.punto_albedrio.action,"REVIEW_CANDIDATE")
        self.assertFalse(p.punto_albedrio.is_authorization); self.assertFalse(p.punto_albedrio.is_execution)
        self.assertEqual((self.cheap.calls,self.fast.calls),(0,0))
    def test_missing_approval_does_not_invoke(self):
        p=self.runtime.plan(self.task); r=self.runtime.execute(self.task,p,None)
        self.assertEqual(r.status,"AWAITING_HUMAN_APPROVAL"); self.assertEqual(self.cheap.calls,0)
    def test_scoped_approval_executes_and_records(self):
        p=self.runtime.plan(self.task)
        a=HumanApproval("approval-1","human-operator","task-001","provider-cheap","provider:invoke",datetime.now(timezone.utc)+timedelta(minutes=5))
        r=self.runtime.execute(self.task,p,a)
        self.assertEqual(r.status,"COMPLETED"); self.assertEqual(r.provider_id,"provider-cheap")
        self.assertEqual((self.cheap.calls,self.fast.calls),(1,0)); self.assertTrue(self.memory.verify()["valid"])
        self.assertTrue(r.output_sha256)
    def test_wrong_provider_or_scope_is_rejected(self):
        p=self.runtime.plan(self.task)
        a=HumanApproval("approval-2","human-operator","task-001","provider-fast","provider:invoke",datetime.now(timezone.utc)+timedelta(minutes=5))
        with self.assertRaises(PermissionError): self.runtime.execute(self.task,p,a)
        self.assertEqual(self.cheap.calls,0)
    def test_expired_approval_is_rejected(self):
        p=self.runtime.plan(self.task)
        a=HumanApproval("approval-3","human-operator","task-001","provider-cheap","provider:invoke",datetime.now(timezone.utc)-timedelta(seconds=1))
        with self.assertRaises(PermissionError): self.runtime.execute(self.task,p,a)
        self.assertEqual(self.cheap.calls,0)
    def test_no_candidate_abstains(self):
        t=EvolutionTask("task-002","vision",{"question":"x"},"human-operator")
        p=self.runtime.plan(t); self.assertEqual(p.status,"ABSTAINED")
        self.assertEqual(p.punto_albedrio.action,"ABSTAIN")
        with self.assertRaises(PermissionError): self.runtime.execute(t,p,None)
    def test_task_payload_is_not_persisted(self):
        p=self.runtime.plan(self.task)
        serialized=" ".join(row[0] for row in self.memory.db.execute("SELECT payload_json FROM payloads"))
        self.assertNotIn("ceunia",serialized.lower()); self.assertTrue(p.payload_sha256)
    def test_duplicate_task_id_is_rejected(self):
        self.runtime.plan(self.task)
        with self.assertRaisesRegex(ValueError,"already_planned"): self.runtime.plan(self.task)

    def test_payload_change_after_planning_is_rejected(self):
        p=self.runtime.plan(self.task)
        changed=EvolutionTask("task-001","summarize",{"question":"tampered"},"human-operator",max_cost_usd=.10,max_latency_ms=200)
        a=HumanApproval("approval-payload","human-operator","task-001","provider-cheap","provider:invoke",datetime.now(timezone.utc)+timedelta(minutes=5))
        with self.assertRaisesRegex(PermissionError,"payload_changed"):
            self.runtime.execute(changed,p,a)
        self.assertEqual(self.cheap.calls,0)
    def test_approval_cannot_be_replayed(self):
        p=self.runtime.plan(self.task)
        a=HumanApproval("approval-replay","human-operator","task-001","provider-cheap","provider:invoke",datetime.now(timezone.utc)+timedelta(minutes=5))
        self.assertEqual(self.runtime.execute(self.task,p,a).status,"COMPLETED")
        with self.assertRaises(PermissionError):
            self.runtime.execute(self.task,p,a)
        self.assertEqual(self.cheap.calls,1)


    def test_task_cannot_be_dispatched_twice_with_new_approval(self):
        p=self.runtime.plan(self.task)
        a1=HumanApproval("approval-once","human-operator","task-001","provider-cheap","provider:invoke",datetime.now(timezone.utc)+timedelta(minutes=5))
        self.assertEqual(self.runtime.execute(self.task,p,a1).status,"COMPLETED")
        a2=HumanApproval("approval-second","human-operator","task-001","provider-cheap","provider:invoke",datetime.now(timezone.utc)+timedelta(minutes=5))
        with self.assertRaisesRegex(PermissionError,"already_consumed"):
            self.runtime.execute(self.task,p,a2)
        self.assertEqual(self.cheap.calls,1)

    def test_runtime_recalls_and_records_memory_episode(self):
        from ceunia.living_memory_engine import LivingMemoryEngine
        engine = LivingMemoryEngine(self.memory)
        prior = engine.store(content="summarize tasks should preserve governance context",
                             source="test", tags=["runtime"])
        self.runtime = EvolutionRuntime(self.memory, [self.fast, self.cheap], memory_engine=engine)
        plan = self.runtime.plan(self.task)
        self.assertIn(prior["memory_id"], plan.memory_ids)
        approval = HumanApproval("approval-memory", "human-operator", "task-001",
                                 "provider-cheap", "provider:invoke",
                                 datetime.now(timezone.utc)+timedelta(minutes=5))
        result = self.runtime.execute(self.task, plan, approval)
        self.assertEqual(result.status, "COMPLETED")
        episodes = engine.retrieve("execution completed", tags=["execution-completed"])
        self.assertTrue(episodes)

    def test_provider_without_hard_budget_contract_is_not_invoked(self):
        class LegacyProvider:
            provider_id="legacy-provider"
            def capabilities(self): return ("summarize",)
            def estimate(self, task): return ProviderEstimate(.01,50)
            def invoke(self, task):
                raise AssertionError("legacy invoke must never be called")
        provider=LegacyProvider()
        runtime=EvolutionRuntime(self.memory,[provider])
        plan=runtime.plan(self.task)
        approval=HumanApproval("approval-legacy","human-operator","task-001",
            "legacy-provider","provider:invoke",
            datetime.now(timezone.utc)+timedelta(minutes=5))
        result=runtime.execute(self.task,plan,approval)
        self.assertEqual(result.status,"FAILED")
        self.assertEqual(result.reason,"provider_invocation_failed")

    def test_provider_reservation_must_attest_hard_enforcement(self):
        class UnboundedProvider(FakeProvider):
            def reserve(self, task, *, max_cost_usd, max_latency_ms, deadline_at):
                self.reservation_calls+=1
                return ProviderReservation("reservation-unbounded",self.provider_id,
                    max_cost_usd,max_latency_ms,deadline_at,False)
        provider=UnboundedProvider("provider-unbounded",.01,50)
        runtime=EvolutionRuntime(self.memory,[provider])
        plan=runtime.plan(self.task)
        approval=HumanApproval("approval-unbounded","human-operator","task-001",
            "provider-unbounded","provider:invoke",
            datetime.now(timezone.utc)+timedelta(minutes=5))
        result=runtime.execute(self.task,plan,approval)
        self.assertEqual(result.status,"FAILED")
        self.assertEqual(provider.calls,0)
        self.assertEqual(provider.reservation_calls,1)

    def test_missing_explicit_budget_limits_prevents_dispatch(self):
        provider=FakeProvider("provider-unbounded",.01,50)
        runtime=EvolutionRuntime(self.memory,[provider])
        task=EvolutionTask("task-no-budget","summarize",{"question":"x"},"human-operator")
        plan=runtime.plan(task)
        approval=HumanApproval("approval-no-budget","human-operator","task-no-budget",
            "provider-unbounded","provider:invoke",
            datetime.now(timezone.utc)+timedelta(minutes=5))
        with self.assertRaisesRegex(PermissionError,"provider_hard_budget_limits_required"):
            runtime.execute(task,plan,approval)
        self.assertEqual(provider.calls,0)
        self.assertEqual(provider.reservation_calls,0)

    def test_actual_provider_usage_overrun_is_explicitly_audited(self):
        provider=OverrunProvider("provider-overrun",.01,100)
        runtime=EvolutionRuntime(self.memory,[provider])
        plan=runtime.plan(self.task)
        approval=HumanApproval("approval-overrun","human-operator","task-001",
            "provider-overrun","provider:invoke",
            datetime.now(timezone.utc)+timedelta(minutes=5))
        result=runtime.execute(self.task,plan,approval)
        self.assertEqual(result.status,"COMPLETED_WITH_LIMIT_BREACH")
        self.assertEqual(provider.calls,1)
        event_types=[row[0] for row in self.memory.db.execute(
            "SELECT event_type FROM events ORDER BY seq")]
        self.assertIn("EXECUTION_LIMIT_EXCEEDED",event_types)
        self.assertTrue(self.memory.verify()["valid"])

    def test_signed_approval_durable_replay_and_budget_pipeline(self):
        private=Ed25519PrivateKey.generate()
        public=private.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw)
        public_b64=base64.b64encode(public).decode("ascii")
        now=datetime.now(timezone.utc)
        key=TrustedEd25519Key(
            key_id="runtime-test-key",issuer="ceunia-controller",
            controller="controller-01",public_key_b64=public_b64,
            public_key_sha256=hashlib.sha256(public).hexdigest(),
            status="ACTIVE",valid_from="2026-01-01T00:00:00Z",
            valid_until="2027-01-01T00:00:00Z")
        verifier=Ed25519KeyRegistryVerifier([key])
        replay=SQLiteApprovalReplayStore(os.path.join(self.tmp.name,"secure-replay.sqlite3"))
        provider=FakeProvider("provider-secure",.02,80)
        runtime=EvolutionRuntime(
            self.memory,[provider],require_signed_approvals=True,
            approval_verifier=verifier,approval_replay_store=replay,
            execution_recovery_store=SQLiteRuntimeRecoveryStore(
                os.path.join(self.tmp.name,"secure-recovery.sqlite3")),
            approval_issuer="ceunia-controller",approval_controller="controller-01")
        task=EvolutionTask(
            "task-secure","summarize",{"question":"ceunia"},"human-operator",
            resource="resource:demo",max_cost_usd=.10,max_latency_ms=200)
        plan=runtime.plan(task)
        unsigned=SignedApprovalClaim(
            issuer="ceunia-controller",controller="controller-01",
            principal="human-operator",approval_id="approval-secure",
            task_id=task.task_id,provider_id=plan.selected_provider,
            capability=task.capability,resource="resource:demo",
            scope=task.required_scope,
            issued_at=(now-timedelta(minutes=1)).isoformat(),
            expires_at=(now+timedelta(minutes=5)).isoformat(),
            nonce="nonce-secure",key_id="runtime-test-key",
            task_digest=plan.task_context_sha256,signature_b64="AA==")
        signature=private.sign(unsigned.signing_bytes())
        claim=SignedApprovalClaim(**{
            **unsigned.__dict__,
            "signature_b64":base64.b64encode(signature).decode("ascii")})
        altered=EvolutionTask(
            task.task_id,task.capability,dict(task.payload),task.requested_by,
            required_scope="provider:invoke:admin",resource="resource:other",
            max_cost_usd=task.max_cost_usd,max_latency_ms=task.max_latency_ms)
        with self.assertRaisesRegex(PermissionError,"task_context_changed_after_planning"):
            runtime.execute(altered,plan,claim)
        result=runtime.execute(task,plan,claim)
        self.assertEqual(result.status,"COMPLETED")
        self.assertTrue(replay.is_consumed("approval-secure"))
        self.assertEqual(provider.calls,1)
        event_types=[row[0] for row in self.memory.db.execute(
            "SELECT event_type FROM events ORDER BY seq")]
        self.assertLess(event_types.index("EXECUTION_AUTHORIZED"),
                        event_types.index("PROVIDER_BUDGET_RESERVED"))
        with self.assertRaisesRegex(PermissionError,"signed_approval_verification_or_replay_rejected"):
            runtime.execute(task,plan,claim)
        self.assertEqual(provider.calls,1)
        self.assertEqual(provider.reservation_calls,1)
        journal=SQLiteRuntimeRecoveryStore(
            os.path.join(self.tmp.name,"secure-recovery.sqlite3"))
        completed=journal.get("task-secure")
        self.assertEqual(completed["state"],"COMPLETED")
        self.assertTrue(completed["metadata"]["reservation_idempotency_key"])
        self.assertTrue(completed["metadata"]["invocation_idempotency_key"])
        self.assertEqual([kind for kind,key in provider.idempotency_keys],["reserve","invoke"])
        self.assertNotEqual(provider.idempotency_keys[0][1],provider.idempotency_keys[1][1])

    def test_secure_mode_rejects_provider_without_idempotency_contract_before_consuming(self):
        class NonIdempotentProvider:
            provider_id="non-idempotent"
            def capabilities(self): return ("summarize",)
            def estimate(self, task): return ProviderEstimate(.01,50)
            def reserve(self, task, *, max_cost_usd, max_latency_ms, deadline_at):
                raise AssertionError("reservation must not be attempted")
            def invoke_reserved(self, task, reservation):
                raise AssertionError("provider must not be invoked")
        provider=NonIdempotentProvider()
        replay=SQLiteApprovalReplayStore(os.path.join(self.tmp.name,"idempotency-replay.sqlite3"))
        runtime=EvolutionRuntime(
            self.memory,[provider],require_signed_approvals=True,
            approval_verifier=lambda key_id,message,signature: True,
            approval_replay_store=replay,
            execution_recovery_store=SQLiteRuntimeRecoveryStore(
                os.path.join(self.tmp.name,"idempotency-recovery.sqlite3")),
            approval_issuer="issuer",approval_controller="controller")
        task=EvolutionTask("task-no-idempotency","summarize",{"question":"x"},
            "human",resource="resource:x",max_cost_usd=.1,max_latency_ms=200)
        plan=runtime.plan(task)
        legacy=HumanApproval("legacy","human",task.task_id,plan.selected_provider,
            task.required_scope,datetime.now(timezone.utc)+timedelta(minutes=5))
        with self.assertRaisesRegex(PermissionError,"provider_idempotency_contract_required"):
            runtime.execute(task,plan,legacy)
        self.assertFalse(replay.is_consumed("legacy"))
        self.assertEqual(runtime.execution_recovery_store.get(task.task_id),None)

    def test_signed_mode_rejects_legacy_human_approval(self):
        private=Ed25519PrivateKey.generate()
        public=private.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw)
        key=TrustedEd25519Key(
            key_id="runtime-test-key",issuer="ceunia-controller",
            controller="controller-01",
            public_key_b64=base64.b64encode(public).decode("ascii"),
            public_key_sha256=hashlib.sha256(public).hexdigest(),
            status="ACTIVE",valid_from="2026-01-01T00:00:00Z",
            valid_until="2027-01-01T00:00:00Z")
        runtime=EvolutionRuntime(
            self.memory,[self.cheap],require_signed_approvals=True,
            approval_verifier=Ed25519KeyRegistryVerifier([key]),
            approval_replay_store=SQLiteApprovalReplayStore(
                os.path.join(self.tmp.name,"secure-replay-legacy.sqlite3")),
            execution_recovery_store=SQLiteRuntimeRecoveryStore(
                os.path.join(self.tmp.name,"secure-recovery-legacy.sqlite3")),
            approval_issuer="ceunia-controller",approval_controller="controller-01")
        task=EvolutionTask("task-signed-required","summarize",{"question":"x"},
            "human-operator",resource="resource:x",max_cost_usd=.1,max_latency_ms=200)
        plan=runtime.plan(task)
        legacy=HumanApproval("legacy-id","human-operator",task.task_id,
            plan.selected_provider,task.required_scope,
            datetime.now(timezone.utc)+timedelta(minutes=5))
        with self.assertRaisesRegex(PermissionError,"signed_approval_claim_required"):
            runtime.execute(task,plan,legacy)
        self.assertEqual(self.cheap.calls,0)

    def test_memory_persists_after_reopen(self):
        self.runtime.plan(self.task); self.memory.close()
        self.memory=VerifiableMemory(self.path)
        self.assertTrue(self.memory.verify()["valid"])
        self.assertGreater(self.memory.verify()["events_checked"],0)

if __name__=="__main__": unittest.main()
