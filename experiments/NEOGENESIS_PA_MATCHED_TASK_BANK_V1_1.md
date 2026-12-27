# NEOGÉNESIS + PUNTO ALBEDRÍO: matched task bank v1.1

## Status and use

Candidate parallel-form task bank for a future feasibility/equivalence pilot. It supersedes v1.0 for future review but does not erase the earlier version or its audit trail.

**No pair is empirically validated as equivalent.** The A/B variants share one behavioral contract and differ only in fixture names, module labels and domain-neutral surface details. Implementations must be prepared from a common template so accidental code-complexity differences do not leak into one form.

Use a disposable teaching repository with synthetic data only. Never run study tasks on production repositories, private employer code or customer data.

## Common task envelope

For every variant:
- same starter-code structure and number of relevant files;
- same public instructions, acceptance criteria, environment and allowed tools;
- same time budget and test command;
- same number and type of public and hidden tests;
- same expected difficulty band;
- same rubric and reviewer evidence packet format;
- no condition-specific clues in task names, branches, logs or commit messages.

A/B labels are coordinator-only. Participant-facing instructions use neutral task IDs.

## Pair 01: input validation

**Shared contract:** Implement a validator for a required text field. Reject empty and whitespace-only strings; accept non-empty Unicode text without normalization or data loss; reject non-string values with the specified exception. Do not trim or rewrite valid input.

- Variant A fixture: account_key in module profile_record.
- Variant B fixture: workspace_key in module project_record.

**Acceptance in both:** empty, spaces-only, tab/newline-only, ASCII-valid, accented and non-Latin Unicode, and non-string cases; exact exception behavior; valid input preserved byte-for-byte at the string level.

## Pair 02: timestamp parsing and normalization

**Shared contract:** Parse ISO-8601 timestamps only when they include a timezone; normalize accepted values to UTC in one canonical representation; reject naive or malformed values.

- Variant A fixture: event field recorded_at.
- Variant B fixture: audit field observed_at.

**Acceptance in both:** trailing Z, positive offset, negative offset, UTC offset, equivalent instants normalize identically, naive timestamp rejected, malformed timestamp rejected, deterministic output.

## Pair 03: append-only event ledger

**Shared contract:** Implement an in-memory event ledger that rejects duplicate event IDs and exposes read snapshots that callers cannot use to mutate stored events.

- Variant A fixture: profile_events, event key event_id.
- Variant B fixture: project_events, event key entry_id.

**Acceptance in both:** unique append succeeds, duplicate append fails without changing state, returned snapshot mutation cannot alter internal state, chronological order is stable, existing records remain unchanged.

## Pair 04: evidence-state round trip

**Shared contract:** Serialize and reload records with the complete fixed evidence vocabulary provisional, verified, negative, unknown. Preserve state labels and evidence references exactly; never promote or erase a state implicitly.

- Variant A fixture: model_assessment records.
- Variant B fixture: workflow_assessment records.

**Acceptance in both:** one record per state survives round trip, references remain identical, unknown remains unknown, negative remains negative, invalid labels are rejected, deterministic serialization.

## Pair 05: canonical export and digest

**Shared contract:** Export event records as canonical JSONL with deterministic key ordering and stable separators, then compute SHA-256 over the exact exported bytes.

- Variant A fixture: session_log records.
- Variant B fixture: review_log records.

**Acceptance in both:** repeated export is byte-identical, record ordering is deterministic, digest matches exported bytes, changing a material field changes the digest, empty history has a documented deterministic representation.

## Pair 06: decision checkpoint basis

**Shared contract:** Create a checkpoint that records the current event-chain basis hash; verify it against the current chain; reject stale or altered bases. Checkpoint creation and validation must never execute the decision.

- Variant A fixture: release_checkpoint.
- Variant B fixture: review_checkpoint.

**Acceptance in both:** valid current basis passes, stale basis fails, altered basis fails, missing basis fails, checkpoint is append-only, no file edits/deployments/permission changes occur.

## Pair 07: chronological outcome retention

**Shared contract:** Retain every evaluation outcome in an append-only chronological history. Later positive outcomes must not overwrite earlier negative outcomes; export and verification must include all records.

- Variant A fixture: quality_trials.
- Variant B fixture: routing_trials.

**Acceptance in both:** negative followed by positive retains both, positive followed by negative retains both, stable chronological export, event references preserved, chain verification detects deletion or alteration.

## Pair 08: numeric boundary validation

**Shared contract:** Implement a closed interval validator for finite numeric values with inclusive lower and upper bounds. Reject booleans, non-numeric values, NaN and infinities.

- Variant A fixture: confidence_score, bounds 0.0 through 1.0.
- Variant B fixture: stability_score, bounds 0.0 through 1.0.

**Acceptance in both:** lower and upper bounds accepted, just-outside values rejected, integer and float accepted, bool/string/None/NaN/positive infinity/negative infinity rejected. Same implementation contract and test count.

## Pair 09: seeded default-value regression

**Shared contract:** Diagnose and fix the same seeded defect class: a missing optional argument receives an incorrect default. Preserve explicit caller-provided values and add a regression test.

- Variant A fixture: default max_attempts incorrectly set to 0 instead of 3.
- Variant B fixture: default retry_limit incorrectly set to 0 instead of 3.

**Acceptance in both:** omitted argument yields 3, explicit zero remains zero if allowed by the contract, explicit positive value is preserved, regression test fails before and passes after the fix, minimal change and evidence-based explanation.

## Pair 10: safe extraction of duplicated pure validation logic

**Shared contract:** Extract the same duplicated pure predicate into one private helper, preserving all public behavior and error semantics.

- Variant A fixture: two functions duplicate a required-text predicate.
- Variant B fixture: two functions duplicate the same required-text predicate under alternate domain names.

**Acceptance in both:** one private helper, both call sites use it, public signatures unchanged, behavior unchanged on the shared edge-case matrix, no unrelated formatting churn.

## Pair 11: source-backed documentation correction

**Shared contract:** Correct a short module reference page with a fixed template and word-count band so it accurately describes one function's inputs, outputs, exceptions and edge cases. Every claim must be supported by source or tests.

- Variant A fixture: profile_record.validate_key.
- Variant B fixture: project_record.validate_key.

**Acceptance in both:** same page structure and approximate length, all required sections present, examples execute, exceptions match implementation, no undocumented behavior is invented.

## Pair 12: cross-module invariant transfer

**Shared contract:** Apply the same event-chain verification invariant to a second, structurally matched module. Verify sequence continuity, previous-hash linkage and tamper detection without depending on the source module.

- Variant A fixture: transfer from profile_events to billing_events.
- Variant B fixture: transfer from project_events to inventory_events.

**Acceptance in both:** independent target-module tests, valid chain passes, changed payload fails, reordered or missing event fails, no hidden import or runtime dependency on the source module, shared abstractions justified.

## Equivalence-pilot freeze sheet

Before testing a pair, record:
- task-bank version and pair ID;
- starter repository commit and environment digest;
- exact task statement and acceptance criteria;
- public/hidden test identifiers and counts;
- allowed tools and time budget;
- expected difficulty band;
- rubric version;
- reviewer/pilot assignment code;
- deviations and missing data.

Do not randomize the main study using a pair until the independent equivalence pilot has assessed it against predeclared margins. A non-significant A/B difference is not proof of equivalence. If evidence is insufficient, label the pair **equivalence unknown** and exclude it from the main study until retested.

## Status

Candidate bank v1.1. Not yet independently reviewed or empirically piloted. No participant assignments or results exist.
