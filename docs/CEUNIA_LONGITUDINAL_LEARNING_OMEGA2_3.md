# CEUNIA Longitudinal Learning Ω2.3

## Purpose
Ω2.3 builds a chronological, reviewable history from approved experiment-learning records.

## Behavior
- Reads only approved `learning_candidate` records.
- Extracts metric, baseline, candidate, direction, outcome, sample count, timestamp, and evidence references from the Ω2.1 record format.
- Groups by normalized metric label and orders observations by local creation timestamp.
- Reports descriptive outcome changes without claiming causal improvement or regression.
- Keeps metrics separate and returns source memory IDs and evidence references.

## Boundaries
- Local creation timestamps are not independent trusted timestamps.
- Same metric labels do not prove matching units, cohorts, versions, or protocols.
- No significance testing, causal inference, automatic approval, or runtime policy updates.
- Records that do not match the known Ω2.1 format are excluded rather than guessed.
- The report is bounded by a caller-supplied record limit.

## Verification
Unit tests cover chronological history, outcome-change signaling, exclusion of unapproved records, metric filtering, invalid inputs, and explicit comparability limitations. CI must pass on the current branch before this increment is called validated.
