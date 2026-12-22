# CEUNIA Ω Runtime Hardening: persistent approval replay protection

**Status:** isolated hardening primitive, proposed for review. Not yet wired into
`EvolutionRuntime`, not a production authorization service.

## What this change provides

- SQLite-backed durable consumption records.
- Atomic `BEGIN IMMEDIATE` transaction before recording a consumed approval.
- Unique constraints on both `approval_id` and `task_id`.
- One-time consumption that survives process restarts.
- Durable receipt lookup by task ID to reconcile a timeout after commit.
- Concurrent-worker test: exactly one worker can consume a task.
- Expiry and timezone-aware timestamp validation, including a second check at the SQLite write-transaction boundary.
- Fail-closed rejection on duplicate approval or task identifiers.

## Security boundary

This store is a replay defense, not an identity system. It does **not**:
- authenticate the human principal;
- verify Ed25519/JWS or another digital signature;
- prove that a claim was issued by an authorized controller;
- implement approval revocation or key rotation;
- provide encrypted storage, tenant isolation, backups, or KMS integration;
- guarantee that an external provider enforces cost/token/time limits.

The runtime integration must first verify a signed approval claim, check issuer,
subject/controller, task, provider, scope, resource, expiry and revocation, and
only then call `consume()`. Consumption must occur before any provider side
effect. A failure to persist consumption must abort execution.

## Integration contract

1. Receive a signed approval claim.
2. Verify signature against a trusted, rotated public-key registry.
3. Validate principal, task, provider, capability/resource and exact scope.
4. Validate expiry and revocation state.
5. Atomically consume `approval_id` and `task_id` using this store.
6. Only after successful consumption, dispatch through an adapter with provider-
   enforced budget, timeout and cancellation controls.
7. Record the decision and outcome in Ω12/CER.

## Validation

Run:

```bash
python -m unittest tests.test_approval_replay_store -v
```

The tests cover persistence, duplicate claims, task-level idempotency, durable receipt lookup, expiry,
timezone validation, and exactly-one-winner concurrency checks across both threads and independent spawned processes. Extended cross-process stress testing and deployment-level file-permission/backup controls remain required. They do not prove cryptographic
authentication, production hardening, or provider-side enforcement.
