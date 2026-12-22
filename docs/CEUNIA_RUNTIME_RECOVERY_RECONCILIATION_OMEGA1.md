# CEUNIA Runtime Recovery and Reconciliation Ω1

**Status:** implementation candidate; draft branch; not production-ready.

## Objective

Prevent a restarted runtime from confusing a provider call that never started with a call whose outcome is unknown. The recovery journal is a durable state machine, not a retry queue.

## State machine

```text
AUTHORIZED
  -> RESERVATION_INTENT
  -> RESERVED
  -> DISPATCH_INTENT
  -> COMPLETED

AUTHORIZED / RESERVATION_INTENT / RESERVED
  -> FAILED_PRE_DISPATCH

RESERVATION_INTENT / RESERVED / DISPATCH_INTENT
  -> OUTCOME_UNKNOWN (conservative interruption/failure)
```

- `AUTHORIZED`: signed approval has been verified and durable anti-replay consumption completed.
- `RESERVATION_INTENT`: runtime is about to ask the provider adapter for a budget reservation.
- `RESERVED`: adapter returned a reservation matching the exact cap and deadline.
- `DISPATCH_INTENT`: durable record written immediately before calling `invoke_reserved_idempotent()` with a stable task-bound key.
- `COMPLETED`: provider returned a structurally valid result and result metadata was journaled.
- `FAILED_PRE_DISPATCH`: failure occurred before provider invocation intent.
- `OUTCOME_UNKNOWN`: invocation may have reached the provider; automatic retry is prohibited.

Each transition uses SQLite `BEGIN IMMEDIATE`, checks the expected prior state, writes the current state and appends a transition record in one transaction. Task ID is unique. A stale or concurrent transition fails closed.

## Restart and operator reconciliation

After restart, inspect `SQLiteRuntimeRecoveryStore.unresolved()`. Do not automatically replay any listed task.

- An entry still in `AUTHORIZED` can be marked `FAILED_PRE_DISPATCH` only after confirming the old worker is no longer active.
- An entry in `RESERVATION_INTENT`, `RESERVED`, or `DISPATCH_INTENT` must be treated as potentially side-effecting and marked `OUTCOME_UNKNOWN` if interrupted.
- Resolve `OUTCOME_UNKNOWN` using authoritative provider request IDs/status and billing evidence. If provider evidence cannot establish whether the call happened, keep it unresolved for human decision.
- A new attempt requires a new task identity and a new signed approval. Never reuse the consumed approval.

The current implementation exposes explicit `mark_interrupted_as_unknown(task_id)`; it does not automatically mark stale tasks because there is no process lease/fencing mechanism yet. Calling it while another worker may still be active would be unsafe.

## Runtime integration

Secure mode requires a persistent `SQLiteRuntimeRecoveryStore`. The runtime journals authorization, reservation intent, reservation receipt, dispatch intent, and completed output digest. If an exception occurs after dispatch intent, the journal becomes `OUTCOME_UNKNOWN`, even when the runtime returns a local failure result. This is intentional: a local exception does not prove the provider did not execute.

## Security and operational boundaries

- This does not provide exactly-once execution across an arbitrary remote provider. Exactly-once effects require provider-side idempotency keys or authoritative request-status reconciliation.
- Secure mode now requires `reserve_idempotent()` and `invoke_reserved_idempotent()` adapter methods and supplies deterministic task-bound idempotency keys for both operations. The adapter must forward these keys to the provider and enforce their uniqueness.
- The journal records both idempotency keys, but cannot prove the remote provider honored them. A provider request-status lookup is still needed for authoritative reconciliation.
- No process lease, fencing token, distributed lock, or multi-host leader election is included.
- SQLite is not encrypted by this module and still requires OS-level permissions, backup/restore, retention and tenant isolation.
- Journal metadata should not contain raw task payloads, secrets, private keys or signature bytes.
- No live provider calls, production credentials, KMS/HSM or deployment changes are included.

## Validation

The accompanying tests cover durable state transitions across reopen, illegal/stale transitions, duplicate task registration, interruption before reservation, interruption after reservation, and no automatic retry after dispatch intent. Runtime integration asserts successful signed execution reaches `COMPLETED`.

CI must run on the exact PR head before merge.
