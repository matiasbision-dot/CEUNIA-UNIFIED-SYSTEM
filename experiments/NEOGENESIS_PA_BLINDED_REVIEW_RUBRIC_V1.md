# NEOGÉNESIS + PUNTO ALBEDRÍO: blinded reviewer rubric v1.0

## Purpose

Score software task outputs independently of workflow condition. Reviewers must not know whether an output came from the conventional condition (C) or the structured Punto Albedrío condition (PA).

## Blinding packet

A coordinator who does not score outputs prepares one packet per task:
- anonymized output ID;
- task statement and frozen acceptance criteria;
- patch/diff with branch, author and workflow metadata removed;
- test results and execution instructions, normalized to the same format;
- concise implementation notes only when needed to run or understand the output.

Remove references to PA logs, condition labels, participant names, commit messages, timestamps that reveal assignment, and distinctive process artifacts. Do not remove technical evidence needed to judge correctness. If a reviewer can infer the condition, they mark the packet as potentially unblinded and explain why.

Reviewers score outputs independently before discussion. Preserve original scores; consensus discussion must not overwrite them.

## Scoring scale

Use a 1–7 ordinal scale. Score each dimension separately. Do not calculate a composite score unless a weighting scheme is preregistered before data collection.

### 1. Problem understanding
- 1: misses the central requirement or solves a different problem.
- 4: addresses the main requirement but overlooks a material edge case or constraint.
- 7: accurately addresses the full requirement, constraints and relevant edge cases.

### 2. Correctness and acceptance criteria
- 1: core behavior fails; acceptance criteria are mostly unmet.
- 4: main path works, but one or more meaningful criteria or boundary cases fail.
- 7: all stated criteria pass, including boundary and negative cases, with no observed unintended behavior.

### 3. Evidence quality
- 1: claims are unsupported, tests are absent/irrelevant, or evidence is misrepresented.
- 4: some claims are supported, but coverage or evidence-to-claim mapping is incomplete.
- 7: material claims map to reproducible tests, measurements or source references; uncertainty is stated accurately.

### 4. Decision appropriateness
- 1: chosen implementation direction ignores evidence or introduces disproportionate risk.
- 4: direction is plausible but alternatives, uncertainty or trade-offs are incompletely handled.
- 7: decision is proportionate to evidence, constraints and risk; trade-offs are explicit.

### 5. Risk and regression handling
- 1: introduces an obvious regression or ignores a material risk.
- 4: handles common risks but leaves a relevant edge case or regression path unaddressed.
- 7: relevant failure modes are considered, regression coverage is present and scope is controlled.

### 6. Maintainability and clarity
- 1: difficult to understand or maintain; unnecessary complexity.
- 4: generally understandable but has avoidable duplication, coupling or unclear naming.
- 7: minimal, coherent change with clear interfaces, useful tests and no unrelated churn.

### 7. Traceability (artifact-only)
- 1: reviewer cannot reconstruct what changed or why from the submitted evidence.
- 4: change and rationale are partly reconstructable, but important links are missing.
- 7: change, rationale, evidence and outcome are clearly linked and independently inspectable.

Traceability is scored from the anonymized evidence packet, not from the presence of a PA-branded document. The coordinator must normalize evidence presentation across conditions without fabricating missing evidence.

## Reviewer confidence

For each dimension, record confidence:
- low: insufficient context or ambiguous acceptance criteria;
- medium: enough evidence for a reasoned score, with some uncertainty;
- high: evidence is direct and criteria are clear.

Reviewers must cite a file, test, line or observed behavior for scores of 1 or 7. If evidence is insufficient, use confidence low and explain; do not guess.

## Separate process metrics

The coordinator, not the blinded reviewers, records:
- traceability completeness against the preregistered checklist;
- decision latency from event timestamps;
- total task time;
- number of consequential decisions;
- rework and regression counts;
- deviations and missing data.

These are not inferred from reviewer opinion.

## Calibration and reliability

Before scoring study outputs, reviewers independently score at least three practice packets not included in the study. Discuss rubric interpretation, then freeze the rubric. Do not recalibrate after seeing condition-level results.

Report per-dimension agreement using an ordinal-appropriate statistic (e.g., weighted kappa for two raters or an ordinal intraclass measure where justified), plus raw score distributions. If reliability is poor, report it and avoid overstating differences.

## Status

Proposed rubric. Requires practice-packet calibration and independent review before pilot use. No participant outputs scored.
