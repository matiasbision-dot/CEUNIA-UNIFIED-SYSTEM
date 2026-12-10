# Task-bank equivalence audit: NEOGÉNESIS + Punto Albedrío

## Audit target

experiments/NEOGENESIS_PA_MATCHED_TASK_BANK_V1.md (v1.0), reviewed against the proposed matched-task crossover design.

## Finding

**v1.0 is not ready for participant randomization.** The pair labels imply matching, but several A/B variants test different behaviors or materially different implementation burdens. A common topic label and a shared acceptance paragraph do not establish equivalent difficulty.

This is a design audit, not an empirical equivalence result. No participants or pilot observations were used.

## Pair-by-pair risk review

| Pair | Risk | Reason | Required correction |
|---|---|---|---|
| 01 input validation | Low | Blank identifiers and whitespace-only labels are close, but input semantics and fixtures should be identical. | Use the same validation contract and boundary cases; vary only fixture/module names. |
| 02 timestamps | High | Requiring aware timestamps differs from parsing/normalizing several offset forms. | Give both variants the same parse, reject, normalize and output contract. |
| 03 append-only history | High | Duplicate rejection and immutable read views are distinct invariants. | Require both invariants in both variants, with parallel data models. |
| 04 evidence classification | High | Adding unknown state differs from preserving negative state through round-trip. | Require full evidence-state preservation, including unknown and negative, in both. |
| 05 deterministic export | High | Canonical serialization and digest generation are separate deliverables. | Require canonical JSONL and SHA-256 in both variants. |
| 06 checkpoint linkage | Medium-high | Writing a basis hash and validating a supplied basis hash have asymmetric scope. | Require create, validate, stale-state rejection and non-execution boundary in both. |
| 07 negative retention | Medium | Retaining failures and preventing overwrite overlap but may exercise different paths. | Use one event sequence and require immutable chronological retention of all outcomes in both. |
| 08 boundary tests | Medium | Range and threshold validators may have different type and inclusivity semantics. | Freeze the same numeric contract and use parallel fixture names only. |
| 09 regression diagnosis | High | A wrong default and transformation-order bug have different diagnostic uncertainty and fix scope. | Seed the same defect class in both variants; vary only module and identifiers. |
| 10 refactor | High | Validation and serialization refactors differ in cognitive load and regression surface. | Refactor the same kind of duplicated pure helper in both variants. |
| 11 documentation | High | A module guide and API example differ in length, evidence density and expected work. | Give both variants the same documentation format, length band and source-backed claims. |
| 12 cross-module transfer | High | Event-chain verification and evidence-state preservation are different capabilities. | Apply the same invariant to two structurally matched target modules in both variants. |

## Revised bank

A parallel bank is added as NEOGENESIS_PA_MATCHED_TASK_BANK_V1_1.md. Each pair now has one frozen behavioral contract and two fixture variants. The intended difference is surface context, not acceptance criteria or implementation scope.

## Required equivalence pilot before recruitment

1. Recruit independent software practitioners who will not participate in the main study and will not score main-study outputs.
2. Give each pilot reviewer only one variant from each pair; counterbalance A/B exposure across reviewers to reduce learning/carryover.
3. Use the same environment, instructions, time budget, tools and hidden-test policy planned for the main study.
4. Each reviewer assesses only one variant of each pair. Record a random pseudonymous reviewer code, completion time, acceptance-test pass/fail, help requests, perceived difficulty (1–7), and reviewer-reported ambiguity. Never allow the same reviewer code to appear in both arms of one pair.
5. Analyze each pair with the versioned analyzer: distribution-free order-statistic intervals for median completion time and perceived difficulty, and conservative Wilson score difference intervals for acceptance pass rate and ambiguity rate. Suggested initial engineering margins: median completion-time ratio within 0.80–1.25; median perceived-difficulty difference within ±1 point on the 1–7 scale; acceptance pass-rate difference within ±10 percentage points; ambiguity-rate difference within ±10 percentage points. These are provisional design thresholds, not validated universal standards.
6. Inspect task-level distributions and qualitative failure modes. Averages alone cannot hide a variant with a materially different failure pattern.
7. Revise any pair outside a margin or with recurring ambiguity, then repeat the equivalence check on fresh reviewers.
8. Freeze only pairs that pass. Exclude unresolved pairs before main-study randomization and document the exclusion.

The analyzer enforces a minimum count per arm, but that floor is not a power calculation. Confidence intervals must fit inside every margin; all-success or all-failure samples with wide Wilson intervals must remain NOT_CLEARED. The pilot size must be determined by feasibility and precision needs; do not claim equivalence from a handful of observations or a non-significant difference. If the data are too sparse to assess the margins, classify the pair as **equivalence unknown**, not equivalent.

## Readiness decision

- v1.0: **not cleared** for participant randomization.
- v1.1: **candidate bank only**, awaiting independent equivalence pilot.
- Main study: **not authorized by this audit**; oversight, consent, privacy and preregistration gates still apply.

## Status

Documentary audit based on task definitions. No task has been empirically validated as equivalent.
