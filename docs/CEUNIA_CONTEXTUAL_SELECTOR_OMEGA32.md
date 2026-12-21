# CEUNIA Contextual Selector Ω3.2

## Purpose
Ω3.2 adds a conservative context-level promotion gate above the Ω2 advisory selector. It consumes precomputed paired out-of-sample (OOS) summaries across independent seeds. It does not infer missing costs, risks, inertia, confidence intervals, or seed-level consistency.

## Evidence motivating the change
The 40,000-episode synthetic MetaPotercia benchmark showed heterogeneous effects. Potercia and MetaPotercia improved pooled MAE by approximately 2.6% and 2.5%, respectively, but family-level behavior diverged sharply: delayed coupling showed substantial gains, while smooth and nonstationary regimes regressed. Unconditional stacking and the tested MetaPotercia+PA arm also regressed in the pooled result. These observations motivate context-specific selection and a conservative baseline fallback. They do not establish real-world efficacy.

## Promotion gates
A candidate is eligible only in its exact predeclared context when all conditions hold:
- At least 30 independent seeds and 100 comparable OOS observations.
- Mean paired relative OOS gain at least 1%.
- Supplied lower confidence bound strictly above 1%.
- At least 60% of independent seeds show positive paired gain.
- Incremental cost <= 0.25, risk <= 0.25, and inertia <= 0.75.

Defaults are provisional policy values, not validated universal constants. Eligible candidates are ranked by conservative lower confidence bound, then cross-seed consistency, mean gain, and lower incremental cost. If none qualifies, retain Core. If no evidence exists for the requested context, wait for evidence.

## Data contract
Callers provide one ContextCandidateSummary per candidate and context: seed_count, sample_count, mean_relative_gain, ci_lower, ci_upper, explicit ci_confidence (must be 0.95), positive_seed_fraction, incremental_cost, risk, inertia, and at least one durable evidence_ref. Cost, risk, and inertia are mandatory, never silently defaulted to zero. Confidence intervals and seed consistency must be computed upstream from paired, independent seed-level OOS aggregates. The selector deliberately does not manufacture these quantities from pooled averages.

## Governance
- Recommendation is not authorization; selection is not execution.
- No weights, resources, or external actions are changed.
- Punto Albedrío remains a deliberation and traceability checkpoint, not an automatic predictor modification.
- Keep negative context-level results in the learning record.
- Predeclare primary contexts and candidates; account for multiple comparisons in confirmatory evaluation.
- Do not promote from synthetic benchmarks to production without representative real-world OOS validation and independent protocol review.

## Verification
Unit tests cover eligible selection, missing-context abstention, baseline fallback, confidence-bound gating, seed consistency, sample and seed floors, cost/risk/inertia guardrails, conservative ranking, and invalid intervals.
