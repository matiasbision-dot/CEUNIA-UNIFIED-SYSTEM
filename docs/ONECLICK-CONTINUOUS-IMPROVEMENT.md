# ONECLICK Continuous Improvement Engine

## Purpose
`core/evolution.py` compares operational batches using resolution rate,
abstention rate, latency and cost. It creates a deterministic assessment
fingerprint and a recommendation for **human review only**.

## Evidence rules
- Every event has a unique ID, outcome, timestamp, latency, cost and evidence source.
- Sandbox observations are explicitly marked and cannot qualify for a production decision.
- Both baseline and candidate must meet the configured sample minimum.
- A candidate is held if resolution rate regresses beyond the configured tolerance,
  or if latency/cost regress beyond that tolerance.
- A zero baseline for latency or cost yields no relative percentage comparison.
- An eligible assessment is not deployment authorization.

## Autonomy boundary
The engine is read-only with respect to production behavior. It does not change
routing weights, prompt policies, provider credentials, spending limits, or
merchant/payment execution. A future policy-update mechanism must require
versioned proposals, offline evaluation, human approval, canary rollout,
automatic rollback and immutable audit records.

## Run
```bash
python -m unittest tests.test_continuous_improvement -v
```

All fixtures in this test suite are synthetic. Passing tests validates the
comparison logic, not real-world ONECLICK performance.
