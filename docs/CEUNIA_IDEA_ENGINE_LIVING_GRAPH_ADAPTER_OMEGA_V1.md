# CEUNIA Idea Engine Ω ↔ Living Graph typed adapter

**Status:** implementation candidate, proposal-only, deterministic local logic.  
**Base:** CEUNIA meta-optimization integration merge `c8947ce3d722dc1f5402bbe4b3ef2df1a4994ac8`.

## What is implemented

- A typed `GraphEvent` contract references existing Living Graph node IDs, optional CER event ID, and a full source Git commit SHA.
- The adapter validates graph schema, referential integrity, content hash, and explicit non-promotion / no-execution / human-review flags.
- Idea Engine generates deterministic candidate pair proposals from the existing graph schema. It does not mutate the graph or add accepted edges.
- Each proposal carries rationale, source references, component scores, a bounded heuristic confidence label, and Punto Albedrío review status.
- A comparison function evaluates a tag-Jaccard-only baseline against the multi-criteria ranking on explicit expected pairs.

## Ranking methods

**Baseline:** Jaccard similarity over tags only.

`J(A,B)=|tags(A)∩tags(B)|/|tags(A)∪tags(B)|`

**Meta ranking:** fixed, transparent weighted heuristic:

- 0.35 tag affinity
- 0.15 tag complementarity (1 − affinity)
- 0.15 cross-domain complementarity
- 0.20 evidence maturity proxy
- 0.15 source-reference coverage

The weights are policy constants, not learned parameters. Novelty is currently a candidate filter (pairs with an existing edge are excluded), so all returned candidates have novelty=1 and novelty is not separately weighted. Evidence maturity is ordinal metadata, not truth. Heuristic confidence is capped at 0.65 and is not a calibrated probability. The benchmark fixture is synthetic and cannot support production superiority claims.

## Integration boundaries

- Graph IDs are preserved; no duplicate graph or memory is introduced.
- Existing accepted relationships are excluded from proposal generation.
- CER event IDs are references, not proof that a CER record was independently verified.
- A Git SHA identifies the source commit but does not prove who authored or approved the event.
- Proposal status stays `proposed`; graph promotion and all consequential actions remain human-controlled.
- The browser Living Graph is still local-first. This Python adapter is a tested integration contract, not a live browser-to-server connection.

## Reproduction

Run:

```bash
PYTHONPATH=. python -m unittest discover -s tests -p "test_idea_engine_graph_adapter.py" -v
PYTHONPATH=. python -m unittest discover -s tests -p "test_metaoptimization_full_integration.py" -v
```

The test fixture reports baseline-vs-meta Precision@K and Recall@K. Report the measured values with the fixture, and do not extrapolate them to production.
