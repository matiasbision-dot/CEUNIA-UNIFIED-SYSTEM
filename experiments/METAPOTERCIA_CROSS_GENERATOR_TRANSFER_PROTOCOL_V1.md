# MetaPotercia v2 — Cross-Generator and Transfer Protocol v1

**Status:** preregistration / experimental protocol. No result is implied by this document.  
**Scope:** isolated research experiment; no production integration, model update, permission change, or autonomous action.  
**Parent:** `main`. The implementation and the prior 64-seed experiment remain untouched.

## 1. Research question

Does candidate-specific MetaPotercia v2 improve out-of-sample prediction error when the data-generating process changes, including transfer to a generator family not used for development?

The prior pooled 64-seed experiment reported a favorable synthetic signal for Core+MetaPotercia versus Core (mean paired MAE difference -0.00027677130; relative change -0.3541%; Bonferroni-adjusted interval [-0.0005026253, -0.00005091728]). This is evidence within that synthetic setup only. The present experiment tests generalization, not whether the previous result can be reproduced again on the same generator.

## 2. Frozen arms

Use the exact implementation and hyperparameters from Potercia v2; no formula, weight, threshold, candidate, or window tuning on the evaluation seeds.

Primary paired contrast:
- **Core:** existing base candidate-selection logic.
- **Core + MetaPotercia:** same Core logic with the candidate-specific MetaPotercia v2 contribution enabled.

Secondary diagnostic arms:
- Baseline (reference candidate / non-adaptive comparator).
- Core + Potercia.
- Core + Potercia + MetaPotercia.

The primary claim, if any, concerns only Core+MetaPotercia versus Core. Secondary arms are descriptive and do not replace the primary contrast.

## 3. Generator families

Create three deterministic families with explicit, independently parameterized dynamics:

1. **Smooth regime:** slowly varying latent signal with autocorrelated noise and gradual drift.
2. **Abrupt regime:** piecewise dynamics with abrupt change points, variable regime duration, and heteroskedastic noise.
3. **Nonstationary interaction:** nonlinear interaction between latent components, changing noise scale, and intermittent shocks.

The exact equations, parameter ranges, candidate definitions, and random-number generation procedure must be committed in the experiment implementation before evaluation. Candidate forecasts must be generated causally from information available at prediction time.

### Development and holdout separation

- Development seeds: 1000–1015, used only for implementation checks and debugging.
- Confirmatory seeds: 2000–2099, used once after the code and configuration are frozen.
- Transfer family: a fourth generator family, **delayed-coupling dynamics**, with a distinct lag structure and delayed regime response. Its equations and parameters must be specified in code before confirmatory runs, but no performance-based tuning or model selection may use its outputs.
- Use separate seed namespaces per family. Record all seeds and generator/configuration hashes in the report.

The transfer family is a genuine structural holdout: no parameter selection, feature design, threshold selection, or formula revision may be based on its outcomes.

## 4. Chronology and leakage controls

Retain the existing v2 chronology unless a code audit demonstrates an indexing defect:
- Warm-up: first 24 observations.
- Train: [24, 360).
- Online validation: [360, 520).
- Out-of-sample evaluation: [520, 720).

At every time step:
1. Construct candidate predictions using only information available before the target is revealed.
2. Freeze the decision and prediction.
3. Reveal the target and score the prediction.
4. Update histories only after scoring.

No OOS or transfer target may influence candidate choice, thresholds, weights, normalization, or state before its prediction. Validation may be used only for predeclared selection rules; no hyperparameter search is allowed. The transfer family is evaluation-only.

## 5. Outcomes and statistical analysis

Primary outcome: paired per-seed OOS MAE difference, defined as
`MAE(Core + MetaPotercia) - MAE(Core)`.
Negative values favor MetaPotercia.

Report separately by generator family and pooled across the three confirmatory families:
- Mean and median paired MAE difference.
- Relative MAE change against Core.
- Paired 95% confidence interval.
- Number of seeds improved / worsened / tied.
- MSE as a secondary metric.
- Candidate-switch counts and decision-trace summaries as mechanism diagnostics, not as evidence of predictive benefit.

For the single primary contrast, report the predeclared 95% interval without post-hoc multiplicity claims. Secondary comparisons must be labelled exploratory and corrected using Holm's procedure within their declared family. Report all results, including neutral and adverse outcomes. Do not select only favorable families or seeds.

Pooled results must not hide family-specific reversals. Before confirmatory execution, freeze these engineering decision thresholds (not empirically calibrated):
- Minimum practically meaningful improvement: at least 0.25% relative MAE reduction.
- Material family-level harm threshold: 0.50% relative MAE worsening.
- Development-scope promise: pooled primary 95% interval entirely below zero, pooled point estimate meets the 0.25% minimum, and no development family exceeds the 0.50% harm threshold.
- Transfer supported: the delayed-coupling holdout's paired 95% interval is entirely below zero and its point estimate meets the 0.25% minimum improvement.
- A family is flagged as materially harmful when its point estimate is at least 0.50% worse than Core, regardless of pooled direction.

These thresholds are engineering choices fixed before confirmatory execution, not claims of universal practical significance. Report all family estimates and intervals regardless of whether a threshold is met.

## 6. Decision gates

- **Promising within tested synthetic scope:** primary pooled interval favors MetaPotercia and no family breaches the predeclared harm threshold.
- **Family-dependent:** pooled result is favorable but family effects materially differ or reverse.
- **No clear effect:** interval includes zero or practical effect is below the predeclared minimum.
- **Harmful:** primary estimate or one or more family estimates breach the predeclared harm threshold.
- **Transfer supported:** the untouched delayed-coupling family independently meets its predeclared criterion. This label is not available merely because the development families improve.

No result from synthetic data alone establishes real-world efficacy.

## 7. Reproducibility and artifacts

CI must:
- Run unit tests for generator determinism, family separation, causal ordering, split isolation, and report completeness.
- Execute confirmatory runs twice from the same frozen commit and compare canonical machine-readable report hashes.
- Emit a machine-readable JSON report and a human-readable Markdown summary.
- Record commit SHA, configuration hash, generator equations/version, seed lists, software versions, per-family outcomes, pooled outcomes, and all confidence intervals.
- Fail if transfer data is read by tuning or selection code, if any target is accessed before prediction freeze, or if duplicate runs differ.

A matching hash demonstrates deterministic execution, not scientific validity.

## 8. Governance and interpretation

This protocol does not authorize merging, production use, autonomous adaptation, or changes to `main`. A favorable result authorizes only a further review and, if warranted, an independently designed external-data study. Preserve code, reports, negative results, and protocol versions as separate traceable artifacts.

**Preregistered conclusion rule:** do not describe MetaPotercia as generally superior unless the confirmatory and transfer gates are both satisfied, and do not describe synthetic transfer as real-world validation.
