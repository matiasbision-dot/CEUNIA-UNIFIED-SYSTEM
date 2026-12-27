# NEOGÉNESIS + PUNTO ALBEDRÍO: matched task bank v1.0

## Use

Synthetic training/evaluation task templates for a future comparative pilot. Instantiate these tasks in a disposable teaching repository with equivalent code complexity. Do not run on production repositories or real customer data.

Each pair is intended to have equivalent acceptance criteria. Before recruitment, independent reviewers must inspect and pilot the variants for difficulty equivalence. If a pair is not equivalent, revise it before randomization.

## Pair 01: input validation

- Variant A: reject blank identifiers and preserve valid Unicode identifiers.
- Variant B: reject whitespace-only labels and preserve valid non-ASCII labels.
- Acceptance: explicit tests for blank, whitespace-only, ASCII-valid and Unicode-valid inputs; no unrelated behavior changes.

## Pair 02: timestamp handling

- Variant A: require timezone-aware timestamps in an event recorder.
- Variant B: normalize Z and explicit UTC offsets while rejecting naive timestamps.
- Acceptance: tests for UTC, positive and negative offsets, Z, and missing timezone; stable normalized representation.

## Pair 03: append-only history

- Variant A: prevent duplicate event identifiers in an in-memory history.
- Variant B: prevent mutation through the public read interface.
- Acceptance: duplicate or mutation attempt is rejected; existing records remain unchanged; tests cover public API behavior.

## Pair 04: evidence classification

- Variant A: add an explicit unknown evidence state without silently promoting it.
- Variant B: preserve a negative evidence state through serialization and reload.
- Acceptance: round-trip tests preserve labels and evidence references; no implicit conversion to verified.

## Pair 05: deterministic export

- Variant A: produce stable JSONL output with canonical key ordering.
- Variant B: produce a stable SHA-256 digest over canonical event records.
- Acceptance: repeated exports are byte-identical; changing a material field changes the digest.

## Pair 06: checkpoint linkage

- Variant A: store the prior event hash as the basis of a decision checkpoint.
- Variant B: reject a checkpoint when its supplied basis hash does not match the current state.
- Acceptance: valid sequential checkpoint passes; stale or altered basis is rejected; no automatic action is executed.

## Pair 07: negative-result retention

- Variant A: ensure failed evaluation records remain in the exported history.
- Variant B: ensure a later positive result does not overwrite an earlier negative result.
- Acceptance: export contains both records in chronological order; verifier confirms the full chain.

## Pair 08: test coverage repair

- Variant A: add boundary tests for an existing range validator.
- Variant B: add boundary tests for an existing threshold validator.
- Acceptance: lower bound, upper bound, just-outside values and invalid types are covered; production behavior is not changed unless a defect is demonstrated.

## Pair 09: regression diagnosis

- Variant A: diagnose a failing test caused by an incorrect default value.
- Variant B: diagnose a failing test caused by incorrect ordering of two transformations.
- Acceptance: minimal fix, regression test, and explanation tied to observed failure.

## Pair 10: safe refactor

- Variant A: extract duplicated validation logic into a private helper.
- Variant B: extract duplicated serialization logic into a private helper.
- Acceptance: public behavior remains unchanged; existing and new tests pass; no unrelated formatting churn.

## Pair 11: documentation fidelity

- Variant A: update a module guide to match actual function behavior.
- Variant B: update an API example to match actual validation and error behavior.
- Acceptance: every claim is supported by source or tests; no undocumented feature is invented.

## Pair 12: cross-module transfer

- Variant A: apply the event-chain verification pattern to a second small module.
- Variant B: apply evidence-level preservation to a second small module.
- Acceptance: behavior is tested independently in the second module; shared abstractions are justified and no hidden dependency on the first task remains.

## Scoring notes

For every instantiated task, freeze:
- repository commit and environment;
- task statement and acceptance criteria;
- expected difficulty band;
- allowed tools and time budget;
- hidden tests and public tests;
- reviewer rubric version.

Do not reveal hidden tests or condition assignment to reviewers. Task pair IDs must be retained for paired analysis. Task variants must not share implementation-specific clues that reveal the condition.

## Status

Proposed task bank. Not yet piloted for equivalence. No participant assignments or results exist.
