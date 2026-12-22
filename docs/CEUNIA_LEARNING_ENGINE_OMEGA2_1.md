# CEUNIA Learning Engine Ω2.1

## Purpose

Ω2.1 converts measured experiment comparisons into reviewable learning candidates.
It does not infer causality, approve knowledge, modify model weights, or change
runtime policies. Approval remains an explicit review action.

## Implemented scope

- Numeric comparison for metrics where lower or higher is better.
- Positive, negative, and neutral outcomes.
- Relative and absolute improvement calculations.
- Minimum two samples and two distinct evidence references.
- Finite-number validation and explicit metric direction.
- Persistent candidate records in Living Memory Ω1.
- Explicit review path for approval, quarantine, or deprecation.
- Negative outcomes are retained as candidates, not discarded.

## Usage

```python
assessment = learning_engine.assess_experiment(
    metric_name="MAE",
    baseline=0.40,
    candidate=0.20,
    direction="lower",
    sample_count=32,
    evidence_refs=["run-001", "run-002"],
)
# assessment.outcome == "positive"
# assessment.status == "candidate"; assessment.approved == False
```

To consolidate, a reviewer must explicitly call `review(..., decision="approve")`
with a rationale and at least two review evidence references.

## Interpretation limits

A positive numeric delta is an observed comparison, not proof of causality or
statistical significance. The caller is responsible for ensuring comparable
baselines, independent/relevant evidence, appropriate sample design, and
metric validity. This release does not implement automatic pattern mining,
semantic contradiction detection, longitudinal benchmarking, or autonomous
policy adaptation.

## Validation

Unit tests cover metric direction, positive/negative/neutral outcomes, invalid
inputs, evidence gates, explicit consolidation, and ledger integrity.
