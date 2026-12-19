# CEUNIA Temporal ↔ Learning Bridge Ω v1

**Status:** proposed integration candidate, review required.  
**Scope:** one-way, local adapter; no remote transport or production synchronization.

## Decision: one evidence authority, two event roles

Do not replace either event model or run two competing learning ledgers.

- **Offline Continuum** is the edge/device journal: local sequence, logical tick, device identity, entity base version, physical timestamp, payload and source hash chain.
- **NEOGENESIS / Learning Continuum** is the central evidence and evolutionary-decision ledger: observations, hypotheses, evaluations, Punto Albedrío and externally reported action results.
- **TemporalLearningBridge** is a one-way, explicit import adapter. It preserves the complete source envelope and source hash as an UNKNOWN observation in the target ledger.

## Import rules

1. Verify the complete local source hash chain and the target Learning Continuum chain before importing.
2. Derive a deterministic target event ID from device and source event IDs.
3. Preserve original source timestamp, logical tick, sequence, version and hashes.
4. Never promote evidence level. Imported events are UNKNOWN until separately evaluated.
5. Never execute actions, make PA decisions, or merge remote state.
6. If source time precedes the target ledger head, block import. Do not silently reorder or rewrite timestamps.
7. Existing target IDs are treated as already imported.

## Important semantic distinction

Logical clocks order events within a device/distributed history; they are not elapsed seconds. Physical timestamps record wall-clock observations. Organic and astronomical references remain separate typed observations. A timestamp conflict is not evidence that either clock is wrong; it is a reconciliation case for review.

## Known limitations

- In-memory only; no durable transactional outbox or cross-device cursor.
- The target runtime currently enforces chronological wall-clock append. This adapter blocks out-of-order imports rather than weakening that invariant.
- The bridge does not provide cryptographic device identity, signatures, encryption, remote transport, or conflict resolution.
- Idempotency is checked against the current target runtime; durable idempotency requires persistent storage and unique constraints.
- No historical offline benchmark is imported or treated as verified by this implementation.

## Validation

Five integration tests cover source-chain validation, complete envelope preservation, idempotency, timestamp-order blocking, and the no-promotion/no-execution boundary. This is a compatibility adapter, not a production sync service.
