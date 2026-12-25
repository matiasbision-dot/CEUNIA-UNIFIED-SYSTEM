# Runtime Process Fencing Ω1

## Purpose

Add a durable, monotonically increasing fencing-token primitive to the Runtime Omega recovery work. A lease identifies the current worker for a task; the token distinguishes a newer owner from a stale process that wakes after its lease expires.

## Contract

- Acquire is serialized with SQLite `BEGIN IMMEDIATE`.
- A non-expired lease cannot be acquired by another worker.
- Expired/released leases can be reacquired with a strictly larger per-task fencing token.
- Renew and release require the exact task, owner and token.
- A stale worker cannot renew or release a newer worker's lease.
- All timestamps must be timezone-aware; lease TTLs must be finite and positive.

## Critical limitation

A fencing token only protects a resource when that resource validates the token at the point of every protected side effect and rejects tokens older than the latest accepted token. This module does not yet integrate lease checks into `EvolutionRuntime.execute` or prove provider-side enforcement. The SQLite implementation is a single-host coordination primitive, not a distributed lock for multi-host deployments or shared network filesystems. Clock synchronization and durable storage guarantees remain deployment concerns.

## Validation

The unit tests cover contention, expiry/reacquisition, monotonic token progression after release and reopen, stale-owner rejection, renewal, timezone validation and persistent-storage enforcement.

## Next integration gates

1. Inject a lease store and stable worker identity into secure runtime.
2. Validate the lease immediately before reservation and dispatch.
3. Require the downstream provider/resource to enforce fencing tokens atomically.
4. Add process-level crash and multi-process tests.
5. Keep provider-specific idempotency and authoritative status reconciliation as separate evidence requirements.
