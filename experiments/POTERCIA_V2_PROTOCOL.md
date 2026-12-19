# CEUNIA Potercia v2 — Experimental Protocol

**Status:** protocol draft for review; no performance claim  
**Date:** 2026-12-09  
**Repository:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Base:** causal-correction branch from PR #41  
**Purpose:** isolate whether Potercia and MetaPotercia add measurable out-of-sample value when they are explicitly connected to the decision rule.

## 1. Motivation and prior evidence

The corrected Untitled130 benchmark (32 fixed seeds) established a causal evaluation path and deterministic report generation. In that run:

- Baseline OOS MAE: 0.07820418.
- Core OOS MAE: 0.07796756.
- CEUNIA_TOTAL OOS MAE: 0.07840658.
- Confidence intervals overlapped; no robust superiority was demonstrated.
- Potercia and MetaPotercia updated internal state but did not directly affect candidate selection in `decide()`.
- `Core+MetaPotercia` and `CEUNIA_TOTAL` used identical configuration flags.
- `TRAIN_END=360` was metadata, not a distinct training stage.

Therefore v2 must change the experiment design before making any claim about predictive contribution. The previous result remains preserved as a historical baseline, not overwritten.

## 2. Primary research question

When candidate predictions are selected using only information available at decision time, does adding a separately specified Potercia signal, MetaPotercia signal, or their combination improve OOS predictive loss relative to the same Core decision system without those signals?

## 3. Operational definitions to freeze before implementation

- **Potercia:** a bounded, time-varying signal combining the candidate's *potencia* (measured predictive contribution) and *inercia* (persistence/stability of that contribution). Its exact formula, normalization, update cadence, bounds, and missing-data behavior must be documented in code and frozen before the confirmatory run.
- **MetaPotercia:** a distinct higher-order signal that evaluates the reliability or context-dependence of Potercia over prior observations. It must not be a duplicate alias or identical flag set. Its formula and influence on the decision score must be independently testable.
- **Decision integration:** signals must have an explicit, inspectable path into candidate scoring or selection. Updating state alone does not count as an intervention.

No formula is asserted by this protocol. The implementation must be derived from the existing code and documented with equations before the confirmatory run.

## 3A. Code audit of the current v1.3 implementation

Audited source: `Untitled130.ipynb` on the causal-correction branch from PR #41 (not the moving `main` branch).

**Current Potercia formula:**
```python
m = mean(abs(error) for error in recent_errors)
performance = 1.0 / (1.0 + m)
inertia = min(1.0, len(recent_errors) / 20.0)
potercia = 0.65 * performance + 0.35 * inertia
```
This is a bounded scalar based on pooled recent absolute errors and sample-count saturation. The current implementation's "inertia" is therefore a history-length proxy, not a measured persistence or momentum of the signal. That distinction must be preserved in documentation and resolved deliberately in v2.

**Current MetaPotercia formula:**
```python
meta_potercia = clip(current_potercia - previous_potercia, -1.0, 1.0)
```
It is a clipped first difference of Potercia.

**Decision-path finding:** `decide()` computes both signals and writes them to `self.state`, but neither value is read afterward to alter candidate scores or the selected candidate. Therefore, in the current code, Potercia and MetaPotercia are state updates only. The benchmark's arm switches change whether those state values are computed, not the chosen candidate through those signals.

**Additional findings:**
- `Core` enables `meta_observer` but disables memory; its history lookup is consequently empty and the observer returns its neutral value.
- `Core+Potercia` enables memory and Potercia, but Potercia itself does not affect selection.
- `Core+MetaPotercia` and `CEUNIA_TOTAL` have identical flags; the old experiment does not contain a distinct MetaPotercia-only arm.
- The existing warm-up/validation loop runs from index 24 through 519. `TRAIN_END=360` is not used to create a separate training stage.
- The current Potercia pools the last eight errors from each candidate into one list, so it does not estimate candidate-specific Potercia.

**Implication for v2:** do not silently relabel the current history-length proxy as inertia, and do not claim that the existing MetaPotercia formula is already a higher-order reliability estimator. Preserve these v1.3 definitions as the audited baseline. Any revised v2 definitions must be explicit, bounded, tested, and versioned as a new mechanism.

## 4. Hypotheses

- **H0-P:** Core+Potercia does not reduce mean paired OOS absolute error relative to Core.
- **H1-P:** Core+Potercia reduces mean paired OOS absolute error relative to Core.
- **H0-M:** Core+MetaPotercia does not reduce mean paired OOS absolute error relative to Core.
- **H1-M:** Core+MetaPotercia reduces mean paired OOS absolute error relative to Core.
- **H0-PM:** Core+Potercia+MetaPotercia does not reduce mean paired OOS absolute error relative to Core.
- **H1-PM:** Core+Potercia+MetaPotercia reduces mean paired OOS absolute error relative to Core.

These are directional research hypotheses, not expected outcomes. Neutral or negative results are valid findings.

## 5. Experimental arms

All arms must use identical data, candidate pool, feature availability, split boundaries, seeds, and execution rules.

| Arm | Decision rule | Purpose |
|---|---|---|
| A | Baseline | Reference without adaptive Core |
| B | Core | Primary comparator |
| C | Core + Potercia | Isolate Potercia |
| D | Core + MetaPotercia | Isolate MetaPotercia |
| E | Core + Potercia + MetaPotercia | Test interaction / combined effect |

Configuration validation must assert that each arm has a unique, intended set of switches and that the actual runtime path matches its declared arm. A test must fail if two arms that are meant to differ resolve to identical configurations.

## 6. Temporal protocol and leakage prevention

Use chronological, non-overlapping stages. Proposed initial split for the existing synthetic series of 720 observations:

- Training: indices [0, 360).
- Validation: indices [360, 520).
- Out-of-sample test: indices [520, 720).

The split is a proposal to be checked against the dataset and code before freeze. If the existing benchmark has different indexing semantics, document and resolve them before implementation; do not silently shift boundaries.

Rules:
1. Fit or initialize any learned parameters using training data only.
2. Select hyperparameters and freeze thresholds using validation data only.
3. Freeze the full configuration before the OOS run.
4. At each time step, form every prediction and choose the candidate using only information available strictly before the target is revealed.
5. Freeze the prediction, then reveal the target, compute loss, and only then update bounded online histories.
6. No OOS target, loss, summary, or future-derived statistic may affect the prediction at that same time step.
7. Reset all arm state independently at the start of each seed and split.
8. Record a timestamped/ordered event trace sufficient to verify the causal sequence.

## 7. Seeds, pairing, and sample size

- Use at least the existing 32 fixed seeds for continuity.
- Run every arm on the same seed and same generated series, enabling paired comparisons.
- Preserve seed list and generator version in the report.
- Do not treat individual time steps as independent experimental replications.
- Report per-seed OOS metrics and paired per-seed differences.
- If increasing the number of seeds, decide and document that before the confirmatory run, not after inspecting results.

## 8. Primary and secondary metrics

**Primary:** per-seed OOS MAE, compared using paired differences against Core.

**Secondary:** OOS MSE, median absolute error, per-seed win/loss counts, prediction coverage, decision-switch frequency, and stability of the selected candidate. Any additional metric must be declared before the run.

Report:
- mean and median paired difference;
- 95% confidence interval for the paired difference, with method specified;
- per-seed results and distribution;
- effect size in absolute units and relative percentage;
- all arm results, including negative and neutral outcomes.

A confidence interval crossing zero is not evidence of a reliable improvement. Avoid interpreting a small percentage change without uncertainty and practical significance.

## 9. Ablation and mechanism checks

Tests must establish:
- Potercia changes the decision score only when its arm is enabled.
- MetaPotercia changes the decision score only when its arm is enabled.
- The combined arm can be distinguished from each individual arm.
- Disabling either signal removes only that signal's contribution.
- Candidate selection is invariant to current/future target data before prediction is frozen.
- Bounds, warm-up, missing values, and reset behavior are deterministic.
- The decision trace records base score, Potercia contribution, MetaPotercia contribution, final score, selected candidate, and the information cutoff.

If a signal updates but never changes a decision or score, report it as a state-only mechanism, not as a demonstrated predictive intervention.

## 10. Reproducibility and artifact requirements

Each run must produce a machine-readable JSON report containing:
- protocol version and code commit SHA;
- dataset/generator version and split boundaries;
- seeds and arm configurations;
- metric definitions and per-seed results;
- paired differences and confidence intervals;
- causal-order validation result;
- deterministic report hash;
- explicit limitations and any deviations from protocol.

CI should execute unit tests and the full fixed-seed experiment twice, then verify identical report hashes. Upload the JSON report as a workflow artifact. Do not auto-commit, auto-push, or publish from notebook execution.

## 11. Decision gates

1. **Code audit:** trace the current Core, Potercia, MetaPotercia, and `decide()` paths; document formulas and state transitions.
2. **Protocol freeze:** approve exact equations, arm switches, split semantics, metrics, and statistical method.
3. **Implementation:** implement the isolated arms on this experimental branch only.
4. **Unit and causal tests:** prove the signal paths and no-leakage ordering.
5. **Pilot:** run a non-confirmatory smoke test to catch implementation defects. Do not use it to tune against OOS.
6. **Confirmatory run:** execute the frozen protocol on all fixed seeds.
7. **Interpretation:** compare paired results, confidence intervals, and mechanism traces. Preserve negative results.
8. **Review:** open a draft PR for inspection. No merge to `main` without explicit authorization.

## 12. Current limitations and non-claims

- The existing benchmark is synthetic and does not establish real-world predictive performance.
- No improvement is claimed for Potercia v2 at protocol stage.
- The proposed split must be reconciled with the actual data-generation and indexing code before freeze.
- The exact Potercia and MetaPotercia equations remain to be audited and specified from the current implementation.
- PR #41 remains a separate draft and must not be merged as part of this experiment.

**Success criterion:** not “CEUNIA wins.” Success is a reproducible experiment that can distinguish a real effect, no effect, or harm without leakage or ambiguous ablations.
