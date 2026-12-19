# CEUNIA Temporal Dual Operator Ω15→64 — v1.0

## Canonical hypothesis

At the present, CEUNIA reads the same observed pair in two directions.

Given previous state (p) and present state (c):

- Retrospective reconstruction: (b = c - p).
- Prospective possibility: (f = c - (-p) = c + p).

For the user's canonical sequence:

| Previous | Present | Retrospective | Prospective |
|---:|---:|---:|---:|
| 9 | 15 | 6 | 24 |
| 15 | 24 | 9 | 39 |
| 24 | 39 | 15 | 63 |

The present is the meta-observation point: it records the pair, its difference, and the sign-reflected prior state before emitting a future candidate.

## Learning loop

1. Observe two consecutive values.
2. Reconstruct the prior state by subtraction.
3. Reflect the sign of the prior state and generate a prospective candidate by addition.
4. Record the candidate before the next observation is known.
5. When the next observation arrives, score CEUNIA against persistence and linear extrapolation.
6. Preserve every prediction/outcome pair for audit and update aggregate scorecards.

## Important mathematical distinction

For this sequence, the prospective operator is the two-term recurrence (f=c+p). The retrospective subtraction (c-p) reconstructs the preceding term in the sequence. This is exact for the supplied recurrence. It is not a universal law of arbitrary time series. Accuracy on real scenarios must be measured out of sample, with predictions timestamped before outcomes are revealed.

## Guardrails

- No future leakage: a prediction is recorded before its outcome is supplied.
- No overwriting of a prediction after the outcome is known.
- Compare under the same observations and horizon.
- Report MAE separately for CEUNIA, persistence, and linear extrapolation.
- A better score is evidence of predictive performance on the tested data, not proof of consciousness or universal predictive superiority.
- PA remains the review gate for decisions with external consequences.
