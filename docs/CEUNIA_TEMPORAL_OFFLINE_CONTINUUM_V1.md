# CEUNIA Temporal & Offline Continuum Ω v1

**Status:** proposed local reference implementation; not a production runtime.

## Purpose

Consolidate the prior CEUNIA work on time and offline continuity into the Metaintelligence / INTER-IA architecture. “Tiempo fuera de línea” has two linked meanings here:

1. **Offline continuity:** the avatar or digital twin can preserve a bounded local state and record events without a live connection, then prepare a verifiable synchronization when connectivity returns.
2. **Temporal plurality:** the system keeps distinct physical, organic, astronomical and informational references rather than forcing them into one universal clock.

Offline does not mean timeless, and it does not mean that a disconnected avatar can observe changes in the absent user. Its local behavior is bounded by cached state, declared policies, local resources and uncertainty.

## Temporal domains

| Domain | Meaning | Handling |
|---|---|---|
| Physical | UTC timestamps and monotonic device time | Timestamp source and timezone must be explicit |
| Organic | Circadian or other user-provided biological observations | Self-reported/measured data with uncertainty; never treated as an exact clock |
| Astronomical | Events such as equinoxes as reproducible external temporal anchors | Requires an ephemeris/source, event definition and uncertainty |
| Informational | Event sequence, state transitions and logical clocks | Orders digital events; does not replace physical elapsed time |

TSDO (Tiempo Sincrónico Digital-Orgánico) is retained as a formulated concept. TIFT / Tiempo Informacional remains a research line. “Organic Clock” remains a hypothesis. Hair/nail growth can at most be a noisy, slow biological observation, not a precise chronometer. Equinoxes can anchor astronomical calendars and comparisons; no portal, dimensional effect or universal synchronization is established by this implementation.

The 3, 6, 9, 15, 24, 39, 63 sequence and the 124 sequence remain hypotheses/observations pending exact definition, provenance, preregistered tests and independent replication. They are not used to drive clocks, authorization, prediction or synchronization.

## Offline Continuum contract

- Local append-only events carry event ID, device ID, sequence, logical tick, entity, base version, event type, UTC occurrence time, payload and previous/current SHA-256.
- Logical clocks order events within and across observed device histories; they do not measure seconds.
- The journal verifies its local hash chain.
- Synchronization produces a review plan: already-present, ready for review, or conflict requiring review. An unknown remote entity version is a conflict; it is never silently treated as version zero.
- No network transmission, automatic merge, conflict overwrite, or remote action occurs.
- A disconnected avatar must expose state age, missing inputs and uncertainty; it must not invent current user state.
- Reconnection is a reconciliation event, not a blind overwrite.

## Architecture integration

The temporal substrate supports:
- INTER-IA transport and read-only identity/audit boundaries;
- Metaintelligence routing and task envelopes;
- Learning Continuum evidence/event replay;
- avatar/digital-twin continuity and Memoria Viva;
- Punto Albedrío as a consultative checkpoint before resolving conflicts or widening behavior.

It does not grant permissions or autonomously execute actions.

## Validation and maturity

The accompanying unit tests validate local event ordering, hash-chain integrity, timezone-aware timestamps, temporal-domain separation, offline sync classification and conflict detection. They do not validate biological time, astronomical prediction, distributed consensus, production persistence, or real-world avatar performance.

Production gates still required: encrypted durable local storage, authenticated device identity, secure backup, remote append-only audit, replay protection across devices, conflict policy, privacy/retention controls, and a sandboxed sync adapter.

## Provenance note

This is a consolidation of concepts discussed in CEUNIA conversations, not a recovered original experiment. Historic numerical claims or older benchmark results must not be attributed to this module. Keep source notes and original artifacts separate from this new implementation.
