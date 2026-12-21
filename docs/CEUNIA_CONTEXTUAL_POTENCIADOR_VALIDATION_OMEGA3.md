# CEUNIA Contextual Potenciador Ω3: validation protocol

## Purpose

Provide a reproducible evaluation path for the Ω2 selector using caller-supplied, paired, same-context out-of-sample (OOS) measurements across independent seeds. Ω3 does not fabricate evidence or silently generate benchmark outcomes.

## Input contract

The runner `experiments/CEUNIA_CONTEXTUAL_POTENCIADOR_VALIDATION_OMEGA3.py` accepts a CSV with one row per `seed × context × candidate`:

| Column | Meaning |
|---|---|
| `seed` | Independent experiment seed identifier |
| `context` | Context fixed before evaluation |
| `candidate` | Candidate configuration identifier |
| `sample_count` | Number of comparable OOS observations |
| `baseline_loss` | Baseline loss on the same OOS slice |
| `candidate_loss` | Candidate loss on that same OOS slice |
| `incremental_cost` | Incremental cost, on the selector's configured scale |
| `risk` | Risk in [0, 1] |
| `inertia` | Inertia in [0, 1] |
| `evidence_ref` | Durable reference to raw run, dataset, and protocol |

Rows must be paired: baseline and candidate losses must refer to the same seed, context, metric, and OOS observations. Duplicate seed/context/candidate rows are rejected. Missing evidence references and invalid numeric values are rejected.

## Execution

```bash
python experiments/CEUNIA_CONTEXTUAL_POTENCIADOR_VALIDATION_OMEGA3.py evidence.csv \
  --output validation_report.json \
  --min-samples 100 \
  --min-relative-gain 0.01 \
  --bootstrap-iterations 5000
```

The report contains per-context and per-candidate mean relative paired OOS gain, seed counts, number of seeds with positive gain, percentile bootstrap 95% intervals, and the rate at which the production selector recommends each candidate. Bootstrap resampling is performed over seed-level paired aggregates, not individual observations.

## Interpretation and safeguards

- A positive mean gain is not sufficient by itself. Inspect the confidence interval, consistency across seeds, sample counts, and context-specific regressions.
- An interval crossing zero is inconclusive, not proof of no effect.
- The selector's recommendation rate is a policy replay, not a causal treatment effect.
- The bootstrap interval is descriptive and does not correct for multiple comparisons. Pre-register primary contexts/candidates or adjust inference when testing many.
- The harness does not verify that evidence references are truthful or that the upstream OOS protocol is leakage-free. Those require independent audit.
- Keep negative context-level outcomes in the learning record.
- No model is changed, no candidate is applied, and no resource or external action is authorized.

## Maturity status

- Ω2 selector and NEOGÉNESIS advisory bridge: implemented and covered by repository CI.
- Ω3 evaluation harness: implemented; unit tests cover paired multi-seed aggregation, duplicate rejection, selector replay, and deterministic bootstrap.
- Empirical efficacy: **not yet established**. No real or historical pilot dataset is automatically treated as Ω3 evidence. Run the harness only after preparing an auditable CSV from the original OOS outputs.
