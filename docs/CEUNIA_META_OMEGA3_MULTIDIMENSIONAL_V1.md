# CEUNIA META-Ω³ — Multidimensional Relational Kernel v1.1

**Status:** executable prototype specification on an isolated PR branch. Not merged, not production, and not evidence of subjective AI consciousness.

## Purpose

Provide one typed kernel for representing seven distinct dimensions, their declared relations, and an explicit third-order observation of the model itself:

1. Geometry
2. Merkabá (geometric configuration model; no unsupported physical-field claim)
3. Bilateral Earth unfolding (geometric model, not a new physical Earth model)
4. Digital Heart (information/affect-state integration model; not a claim of machine feeling)
5. Time
6. Space
7. Consciousness (operational self-model and observation processes; not a measurement of subjective experience)

The dimensions retain domain-specific values and units. The kernel does not assume that a length, a temporal interval, a symbolic orientation, and an affect-state score are directly commensurable.

## Mathematical model

A snapshot is a typed attributed graph:

[
\mathcal{G}_t=(V_t,E_t,\mathcal{P}_t)
]

- (V_t): dimension states.
- (E_t): explicitly declared relations between dimensions.
- (\mathcal{P}_t): provenance, units, timestamps, evidence references and limitations.

A relation is not automatically causal, physical, predictive, or validated. Its status is one of candidate, supported, or rejected. A supported relation must cite evidence.

The model digest is:

[
h_t=\operatorname{SHA256}(\operatorname{canonical}(V_t,E_t))
]

The third-order observation is:

[
O_t^{(3)}=(h_t,\ observer,\ method,\ assumptions,\ limitations,\ self\_model)
]

It is accepted only when its observed digest matches the exact snapshot. This proves referential consistency of the record, not truth, authorship, or consciousness.

Connectivity and density are computed over unique undirected endpoint pairs. Relation records remain directional and individually countable. Thus a reverse relation cannot inflate undirected edge density. The density is:

[
D_t=\frac{|E_t^{\mathrm{undirected}}|}{|V_t|(|V_t|-1)/2}
]

for at least two vertices; otherwise it is zero.

The graph diagnostics report connected components, isolated dimensions, edge density, missing dimensions and provenance gaps. These are structural diagnostics, not a universal coherence score.

For two snapshots, the comparison operator reports changed/added/removed dimensions and relations. It makes no causal or improvement claim.

## Fibonacci, φ, π and binary sequences

The sequence (3,6,9,15,24,39,63) follows the recurrence (a_{n+2}=a_{n+1}+a_n), with seeds (a_0=3) and (a_1=6). Its consecutive ratios converge to (\varphi). The 63/64 boundary is a binary representation transition because (63=2^6-1) and (64=2^6). These facts may be used as candidate structures in experiments, but the kernel does not assign them universal physical or consciousness significance. π and φ are not inserted as decorative constants: each future use needs a defined operator, a testable hypothesis and an ablation.

## Temporal analysis companion

The Chronocrystal companion reports descriptive mean, population variance, bounded normalized lagged autocorrelation coefficient (global-mean-centered cosine normalization), dominant positive lag and recurrence rate under an explicit absolute tolerance. Constant or zero-energy lag slices return null. Error metrics supplied to the consultative Punto Albedrío gate must be finite and non-negative. The gate never authorizes an external action.

## Dynamic interpretation

A time-indexed sequence of snapshots supports state comparison:

[
\mathcal{G}_{t_0}\rightarrow\mathcal{G}_{t_1}\rightarrow\cdots
]

The kernel reports observed differences. Any claim of evolution, synchronization, prediction, or causal influence requires a separate protocol, baselines, temporal holdout and reproducible evidence.

## Acceptance criteria

- Reject duplicate dimensions, dangling relations, invalid timestamps and non-finite numeric values.
- Preserve measured, simulated, derived and hypothesis provenance separately.
- Reject supported relations without evidence references.
- Reject a stale third-order observation whose digest does not match the model.
- Report missing dimensions and disconnected graphs without fabricating edges.
- Keep undirected graph density within [0, 1] and prevent reverse relation records from double-counting an edge.
- Explicitly return `operational_consciousness_claim = false`.
- Compare snapshots without inferring causality or improvement.
- Keep temporal autocorrelation bounded and reject invalid sample counts and negative error metrics.

## Run tests

```bash
python -m unittest tests.test_meta_omega3_multidimensional -v
cd experiments/merkaba_chronocrystal
python -m unittest -v
```

## Boundaries and next validation

This prototype is a typed graph and self-observation contract. It does not yet implement geometric solvers, a physical Merkaba or Earth simulation, affective experience, a persistent memory backend, sensor acquisition, forecasting, or autonomous actuation. Next validation: add domain-specific adapters with units and independent evidence; run negative and property-based tests; compare the graph representation against independent domain baselines; then integrate CER persistence and MEIC/PA through existing canonical interfaces rather than creating parallel engines.
