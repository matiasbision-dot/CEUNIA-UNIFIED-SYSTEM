# CEUNIA Ω8: Synthetic confirmation-quality audit

## Objective
Measure confirmation quality before tuning Ω7's temporal confirmation rule. This is a deterministic synthetic rehearsal, not real-world validation.

## Frozen design
- 20 seeds per scenario
- 60 observations per sequence
- rolling reference/recent windows: 5 observations each
- exploratory drift threshold: absolute mean difference >= 0.6
- policies: two consecutive positives; positives separated by 3 steps; positives separated by 5 steps (non-overlap proxy)

## Scenario strata
Stable baseline, one isolated spike, persistent shift, transient shift, and shift followed by recovery.

## Metrics
- Confirmation rate
- False-confirmation rate
- Detection delay relative to shift start (persistent/recovery scenarios only)
- Wait cost (steps between first detection and confirmation)

## Interpretation guardrails
- Results describe only this generator and these thresholds.
- A time gap does not establish statistical independence.
- Non-overlap is only a proxy for reducing dependence, not proof of independence.
- Do not optimize one metric in isolation: report false confirmations alongside delay and confirmation rate.
- No operational actions, model changes, permission changes, or autonomy changes are enabled.

## Next gate
Before threshold selection, inspect the generated per-scenario results, verify the detector and label logic, then design a blinded synthetic-to-real qualification plan. Real-world data collection requires separate authorization, consent and safeguards.
