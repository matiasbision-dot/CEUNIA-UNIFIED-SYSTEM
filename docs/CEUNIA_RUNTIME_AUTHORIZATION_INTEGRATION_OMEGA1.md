# CEUNIA Runtime Authorization Integration Ω1

**Status:** draft integration candidate targeting the Evolution Runtime branch, not `main`. CI and independent security review are required before any merge.

## Integrated order

```text
Task + plan
  -> recompute complete task-context digest
  -> verify signed approval (Ed25519 + trusted key registry)
  -> atomically consume approval_id + task_id (SQLite replay store)
  -> reserve exact provider cost cap + deadline
  -> invoke only through invoke_reserved()
  -> append outcome and evidence metadata
```

The Punto Albedrío recommendation remains consultative. It does not create or sign an approval. The signed claim is a separate authorization artifact supplied by the configured controller.

## Secure runtime configuration

The secure path is opt-in and requires all of:

- `require_signed_approvals=True`
- `approval_verifier=Ed25519KeyRegistryVerifier(...)`
- `approval_replay_store=SQLiteApprovalReplayStore("/durable/path/approvals.sqlite3")`
- configured trusted `approval_issuer` and `approval_controller`
- an explicit `EvolutionTask.resource`
- provider adapters implementing `reserve()` and `invoke_reserved()`

The task digest binds task ID, capability, requesting principal, required scope, resource, cost and latency caps, and canonical payload. Changing any of these after planning invalidates the plan before approval consumption.

## Fail-closed behavior

- A legacy local `HumanApproval` is rejected when secure mode is enabled.
- Missing verifier, replay store, issuer, controller, resource, signed claim, or provider budget contract blocks execution.
- A bad signature, wrong issuer/controller, wrong principal/task/provider/capability/resource/scope/digest, expiry, unknown/inactive key, or replayed ID blocks execution.
- Replay consumption commits before budget reservation and provider invocation. If the SQLite write fails, no provider reservation or invocation occurs.
- An approval is consumed even if later budget reservation fails. The operator must issue a new approval for a retry.
- The adapter must reserve the exact configured cost cap and deadline and affirm `hard_enforced=True`. This is an interface assertion, not cryptographic proof of remote enforcement.

## Evidence and privacy

CER/Ω12 records approval ID, principal, provider, scope, expiry, signed-claim fingerprint, replay-consumption timestamp, reservation metadata, and outcome hashes. It does not record signature bytes, private keys, or raw task payloads in these events.

## Remaining production gates

1. Authenticated registry distribution, bounded refresh/cache, durable revocation and key rotation.
2. SQLite encryption at rest, OS-level access controls, backups/restore, retention and multi-tenant isolation.
3. Provider-specific proof and tests for hard budget enforcement, cancellation and deadline handling.
4. Durable plan recovery and reconciliation after process restart.
5. End-to-end concurrency and fault-injection tests across separate runtime processes.
6. Independent security review and deployment-specific threat model.

No production signing keys, KMS/HSM, live provider credentials, provider calls, deployment, or external publication are included.
