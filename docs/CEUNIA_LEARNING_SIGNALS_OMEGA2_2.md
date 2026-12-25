# CEUNIA Learning Signals Ω2.2

## Purpose
Ω2.2 adds deterministic, read-only pattern and contradiction signals over explicitly approved experiment-learning records.

## Behavior
- Reads only `learning_candidate` records in `approved` status.
- Groups experiment outcomes by normalized metric label.
- Emits a recurrence signal when the configured minimum number of records and distinct evidence references is met.
- Emits a contradiction signal when approved records for the same normalized metric include both positive and negative outcomes.
- Returns memory IDs and evidence references so a reviewer can inspect the underlying records.

## Guardrails
- No candidate is promoted or approved by this detector.
- No conflict is resolved automatically.
- No causal inference, statistical significance, or generalization is claimed.
- The current metric grouping is lexical normalization, not semantic equivalence. Different labels may describe the same metric, and identical labels may hide different cohorts, versions, units, or protocols.
- Retrieval is local and bounded to 10,000 approved records per analysis call; larger ledgers require pagination before operational use.
- Findings are review signals, not validated conclusions or runtime policy changes.

## Verification
Unit tests cover recurrence, contradictory outcomes, exclusion of unapproved candidates, and input validation. The CI result must be checked on the branch after commit before this increment is called validated.
