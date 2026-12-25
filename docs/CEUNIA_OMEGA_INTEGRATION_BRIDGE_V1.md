# CEUNIA Ω Integration Bridge v1.0

## Purpose

Provide a narrow, auditable linkage between three existing artifacts:
1. a temporal opportunity cycle;
2. an append-only Recursive Living Memory episode;
3. a recursive evolution CER produced by the existing observation → MEIC/Punto Albedrío bridge.

This is an interoperability layer, not a new decision engine or a second memory system.

## Contract

`CEUNIAOmegaIntegrationBridge.link_assessment(...)` validates:
- the temporal-cycle schema, canonical identity hash and derived cycle ID;
- the Living Memory schema and content hash;
- that the selected episode references the same cycle ID and cycle hash;
- the recursive CER schema and content hash;
- that the CER explicitly records `execution_performed: false`.

It then stores a content-addressed linkage record in the injected `memory_store`.

## Governance boundaries

- The adapter does not generate proposals or evaluate alternatives.
- Existing `RecursiveEvolutionBridge` and `MEICStaff` remain responsible for their current assessment behavior.
- Linkage never grants authorization and never executes an action.
- The record keeps `proposed`, `evaluated`, `authorized`, and `executed` distinct.
- Punto Albedrío remains consultative; human review is surfaced, not bypassed.
- SHA-256 detects content changes relative to the supplied digest. It does not prove truth, authorship, identity, or trusted external time.

## Persistence boundary

The bridge accepts an injected store. The compatibility path using `core.memory.CEUNIAMemory` is in-process and volatile.

`Omega12LivingMemoryStoreAdapter` persists the serialized link as an observed relation record through `LivingMemoryEngine` and its SQLite-backed Ω12 hash chain. It returns a storage reference (memory ID, event ID and event hash) separately from `link_sha256`, which continues to cover only the bridge payload.

The Ω12 ledger is locally tamper-evident, not a digital signature or trusted timestamp. This adapter does not provide encryption, backup, secure deletion, multi-user synchronization, distributed transactions, or rollback. Those remain deployment responsibilities and require separate evidence.

## Verification

Run:

```bash
python -m unittest tests.test_omega_integration_bridge
```

The contract tests cover successful linkage, durable Ω12 persistence/reopen, memory tampering, cycle-reference mismatch, and CER tampering. Full repository CI remains the merge gate.
