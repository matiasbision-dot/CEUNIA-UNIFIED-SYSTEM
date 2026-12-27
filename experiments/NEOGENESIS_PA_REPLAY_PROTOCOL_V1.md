# NEOGÉNESIS + PUNTO ALBEDRÍO: deterministic replay protocol v1.0

## Purpose

Verify the reference runtime's observable software properties before designing a human-rated comparative study. This replay is a harness check, not an efficacy benchmark.

## Frozen fixture cases

Four deterministic scenarios exercise all Punto Albedrío choices:
- verified positive evidence → continue;
- negative holdout evidence → stop;
- provisional evidence with replication pending → wait;
- verified constraint violation with a bounded alternative → transform.

Each scenario records an observation, a PA checkpoint and an outcome record. All timestamps and evidence references are fixed. No external action is executed.

## Primary checks

1. Every event is recorded in chronological order with a unique identifier.
2. Every PA checkpoint references the prior event-state hash.
3. The SHA-256 chain verifies.
4. A negative evidence event remains present.
5. All four decision types are represented.
6. Two complete replays produce identical event and report hashes.

## Interpretation

Passing checks show that the tested runtime can preserve and replay this fixed synthetic event stream with deterministic traceability. They do not show that PA decisions are optimal, that NEOGÉNESIS improves development outcomes, or that CEUNIA has subjective consciousness or autonomous agency.

## Next confirmatory study

A separate, preregistered comparison is required:
- matched development tasks;
- conventional process versus process with structured observation and PA;
- independent blinded evaluators;
- outcomes covering decision quality, traceability, regression rate and decision latency;
- participant/task clustering and a predeclared analysis plan;
- no tuning on holdout tasks.

## Status

Synthetic replay protocol and implementation. No human participant data and no live-system efficacy results.
