# NEOGÉNESIS + PUNTO ALBEDRÍO: allocation and data dictionary v1.0

## Allocation procedure

This file defines a reproducible allocation method for the proposed pilot. It is not an assignment list and contains no participant information.

1. A coordinator selects four matched task pairs from the twelve-pair task bank only after an independent equivalence review. Record the selected pair IDs and task-bank commit before recruitment.
2. Freeze the repository snapshot, environment, acceptance criteria, time budget, hidden tests and rubric version.
3. Generate a random 256-bit study seed using an approved cryptographically secure random source. Store it in a restricted study record before the first assignment; publish only its SHA-256 commitment in the preregistration. Reveal the seed after data collection so allocation can be reproduced.
4. For each participant, derive a deterministic pseudorandom stream from the study seed and a participant study code. Do not use names, email addresses or other direct identifiers as seed material.
5. Randomize the order of the four task pairs. Within each pair, randomize which matched variant is assigned to C or PA. Counterbalance condition order across participants using blocks, with block size and incomplete-block handling frozen before recruitment.
6. Schedule the eight task instances across at least two sessions. Avoid placing both variants of the same task pair in the same session where practical, and counterbalance C-first versus PA-first order.
7. Keep the assignment table separate from reviewer packets and participant identity records. Reviewers receive anonymized output IDs only.
8. Record all deviations, reassignments and incomplete tasks. Never silently regenerate assignments after seeing outcomes.

The coordinator must publish the allocation code, version, seed commitment, selected task-pair IDs and a timestamped preregistration before data collection. Do not publish the secret seed until the study closes.

## Data dictionary

| Field | Type | Meaning |
|---|---|---|
| study_code | string | Random pseudonymous participant code |
| task_pair_id | string | Frozen matched-pair identifier |
| task_variant | string | Variant A or B |
| condition | enum | C or PA |
| order_index | integer | Participant's sequence position |
| session_index | integer | Session number |
| start_time_utc | ISO-8601 | Task start timestamp |
| end_time_utc | ISO-8601 | Task end timestamp |
| decision_event_count | integer | Consequential decisions recorded |
| pa_checkpoint_count | integer | PA checkpoints, zero in C unless participant independently records them |
| acceptance_pass | boolean | Frozen acceptance criteria passed |
| regression_count | integer | Confirmed regressions against frozen baseline |
| rework_minutes | number | Time spent correcting after review |
| decision_latency_seconds | number/null | Trigger-to-recorded-decision time, where defined |
| reviewer_packet_id | string | Blind packet identifier |
| reviewer_code | string | Random pseudonymous code for an independent task-equivalence pilot reviewer or blinded output reviewer |
| rubric_version | string | Frozen rubric identifier |
| rubric_dimension | integer | 1–7 score for one rubric dimension |
| reviewer_confidence | enum | low, medium, high |
| protocol_deviation | string/null | Deviation description without direct identifiers |
| missingness_reason | string/null | Reason a field is missing |

## Task-equivalence pilot data\n\nFor each task pair, one pilot reviewer may assess only one of A or B. The same reviewer may assess other pairs, but must never assess both variants of the same pair. The analyzer requires a unique reviewer_code within each pair and rejects cross-variant duplication. Keep this code pseudonymous and separate from identity records.\n\nThe equivalence analyzer applies distribution-free order-statistic intervals to median completion time and difficulty, plus conservative Wilson score difference intervals to acceptance and ambiguity rates. It screens all four outcomes against the frozen engineering margins. A SCREEN_PASS is only a pilot screening result, not proof of universal equivalence.\n\n## Data minimization and security

- Do not collect participant names in the analysis dataset.
- Keep the re-identification key separately with restricted access.
- Do not upload employer source code, secrets, credentials, personal customer data or private repository history.
- Use a disposable task repository populated only with synthetic training material.
- Define retention and deletion dates before recruitment.
- Encrypt storage and transfer using institutionally approved controls.
- Do not include raw participant narratives in public reports without separate consent and de-identification review.

## Analysis-ready checks

Before unblinding, verify:
- every assignment maps to one frozen task pair and variant;
- each participant has at most one observation per pair per condition;
- order and session fields are valid;
- timestamps include timezone and end_time is not earlier than start_time;
- rubric scores are integers 1–7;
- missingness and protocol deviations are explicit;
- reviewer identity is not present in participant-facing task materials;
- condition labels are unavailable to blinded reviewers.

## Status

Allocation and data schema proposal. No random seed, participant assignments or personal data have been generated.
