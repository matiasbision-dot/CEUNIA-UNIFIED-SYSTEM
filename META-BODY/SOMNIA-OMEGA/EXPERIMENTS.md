# SOMNIA Ω 0.1 — experiment plan

All experiments begin with synthetic data or passive observation. No biological treatment is tested.

## EXP-00 — synthetic pipeline

**Goal:** verify event ingestion, quality flags, missing-data handling, consent checks, policy decisions and ledger integrity.

**Pass criteria:** deterministic replay; invalid / missing values rejected or marked; no output action without authorization; export preserves provenance.

## EXP-01 — passive sensing feasibility

**Goal:** compare selected sensor output with a reference device or suitable reference protocol for movement / respiration / sleep-wake estimates.

**Method:** passive recording only; no automatic intervention. Document sensor model, firmware, placement, population and limitations.

**Metrics:** data availability, signal quality, agreement with reference, false detections, missingness and comfort.

Do not claim clinical validity from a small personal pilot.

## EXP-02 — environment adaptation usability

**Goal:** compare fixed environment with user-authorized adaptive light / sound / climate settings.

**Method:** randomized or counterbalanced nights where practical; preserve normal sleep opportunity and user control.

**Metrics:** user-rated comfort, awakenings, time to settle, sleep duration, environment stability, manual overrides and adverse effects.

## EXP-03 — vibration comfort feasibility

**Goal:** assess acceptability of optional low-intensity vibration as a comfort feature only.

**Method:** only after independent safety review, explicit opt-in, conservative manufacturer-supported settings and immediate stop. Do not target sleep stages or claim tissue recovery.

**Metrics:** comfort, sleep disruption, stop requests, next-morning rating and any adverse response.

## EXP-04 — adaptive policy / Punto Albedrío

**Goal:** compare fixed rules with contextual rules that can act, ask, wait or abstain.

**Metrics:** unnecessary actions avoided, authorization compliance, safe-default recovery, false adaptation, user overrides and reproducibility.

## EXP-05 — longitudinal learning

**Goal:** evaluate whether personalization improves comfort without increasing interruptions or reducing autonomy.

**Method:** pre-register baseline, duration, outcomes and stopping criteria; preserve all nights including missing / unfavorable observations.

**Promotion gate:** sustained improvement against baseline, no material safety regression, no privacy regression and reproducible analysis.

## Reporting

Every report must identify protocol and version, synthetic / real data status, sensor and firmware, dates and missing data, primary and secondary outcomes, adverse events and overrides, analysis code and hash, limitations and unresolved uncertainty.

No result is promoted from design to validated status without completed evidence.
