# NEOGÉNESIS + PUNTO ALBEDRÍO: comparative study protocol v1.0

## Research question

Does a structured observe → hypothesize → evaluate → Punto Albedrío → measure loop improve the quality and traceability of software-development decisions compared with a conventional development workflow, without imposing unacceptable decision latency?

This is a prospective study protocol. No participant data have been collected and no efficacy result is claimed.

## Conditions

- **Control (C):** conventional task execution using the repository's normal issue, implementation, test and review workflow. The participant may use their ordinary tools and judgment. The study does not forbid informal reflection.
- **Intervention (PA):** the same workflow plus an explicit event record for consequential observations, hypotheses, evidence evaluations, a PA choice (continue, transform, wait, stop), rationale, evidence references and outcome.

The intervention runtime is a logging and decision-support instrument. It does not autonomously edit files, deploy code, change permissions or execute decisions.

## Design

Use a randomized, counterbalanced, matched-task crossover pilot:
- Recruit software practitioners with varied experience; record experience bands before assignment.
- Each participant completes four matched task pairs (eight task instances), split across at least two sessions.
- Within each pair, assign one variant to C and the matched variant to PA. Randomize order and counterbalance which variant appears in each condition.
- Avoid giving a participant the exact same task twice. Use parallel variants with equivalent acceptance criteria.
- Randomize pair order and condition sequence using a seed committed before data collection.
- Record deviations, assistance, tool failures and incomplete tasks.
- Use at least two independent reviewers per output. Reviewers are blind to condition and participant identity; remove condition-revealing metadata from review packets.

The pilot estimates feasibility, variance, reviewer agreement and plausible effect sizes. It is not automatically a confirmatory efficacy study. Determine confirmatory sample size from pilot variance and a predeclared smallest effect of practical interest, with 80–90% power and family-wise error control for multiple primary outcomes.

## Primary outcomes

1. **Decision quality:** blinded reviewer score using a frozen 1–7 rubric covering problem understanding, evidence use, appropriateness of decision, risk handling and acceptance-criteria satisfaction.
2. **Traceability completeness:** proportion of consequential decisions with a timestamp, state/basis reference, rationale, evidence reference, selected action and recorded outcome.

## Secondary outcomes

- Regression rate per completed task.
- Acceptance-test pass rate.
- Rework required after independent review.
- Decision latency and total task completion time.
- Number of unsupported claims or evidence-level misclassifications.
- Negative-result retention and whether later decisions correctly account for them.
- Reviewer agreement and participant-reported workload.

Do not combine these into a single weighted score unless the weighting is predeclared and separately justified.

## Analysis plan

- Primary estimand: within-participant, within-matched-pair difference between PA and C.
- Report paired effect estimates, confidence intervals, raw distributions and missingness.
- Account for participant and task-pair clustering; use a mixed-effects model or participant-cluster bootstrap selected before unblinding.
- Report reviewer agreement and sensitivity analyses for disagreements.
- Analyze task time separately from decision latency.
- Preserve intention-to-treat assignment; report protocol deviations and per-protocol sensitivity separately.
- No tuning of thresholds, rubrics or task inclusion using outcome results.
- Publish null, negative and inconclusive results with the same visibility as positive results.

## Governance and consent

Before recruitment, provide a plain-language consent form. Collect only necessary professional experience and task-performance data. Do not include private repository secrets, credentials, personal customer data or confidential employer code. Participants may withdraw. Store identifiers separately from task records, restrict access and define a deletion schedule before collection.

## Decision gates

- **Gate 0, readiness:** freeze tasks, rubrics, randomization procedure, analysis code and consent materials.
- **Gate 1, pilot:** establish feasibility, reviewer reliability, missingness, workload and variance. Do not claim efficacy.
- **Gate 2, confirmatory:** calculate sample size from pilot estimates, preregister hypotheses and analysis, then collect a new holdout cohort.
- **Gate 3, transfer:** replicate on a distinct codebase or module before claiming generalization.

## Stop / revise criteria

Pause the study if condition blinding is materially broken, task variants are not equivalent, data leakage occurs, participant privacy is compromised, or the PA process creates unacceptable workload. Revise and preregister again rather than silently changing the protocol mid-study.

## Interpretation boundary

A positive result would support the tested workflow under the tested task conditions, not prove universal benefit, consciousness or autonomous agency. A null result is informative: it may indicate no benefit, insufficient power, weak implementation or an unsuitable task domain. Distinguish these explanations with evidence rather than assumption.

## Status

Protocol only. Awaiting task-bank review, ethics/consent preparation and pilot readiness. No participants recruited.
