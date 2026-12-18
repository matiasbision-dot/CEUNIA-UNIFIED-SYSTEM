# CEUNIA Meta-Learning Protocol v1.0

**Purpose:** make CEUNIA improve not only from outcomes, but from evidence about the learning process itself.

## 1. Two nested loops

### Object-level learning
Observe -> predict/simulate -> act or evaluate -> measure -> update the model.

### Meta-learning
Evaluate how the object-level learner performed -> identify which learning mechanism helped or harmed -> adjust the learning strategy -> test the adjustment under new conditions.

The meta-loop must not silently rewrite the object-level result. Preserve the original observation, model version, configuration, seed, metric definition and outcome.

## 2. Evidence ledger

For every experiment, record:

- Experiment ID, timestamp, code commit and environment.
- Hypothesis stated before execution.
- Dataset provenance, synthetic/real label, sample size, seeds and exclusions.
- Baseline, candidate variants and controlled differences.
- Primary metric, secondary metrics and direction of improvement.
- Raw result artifact, summary, hash and reproducibility instructions.
- Limitations, anomalies, negative results and unresolved questions.
- Decision: retain, revise, replicate, or reject.

A hash protects integrity after recording; it does not prove that source data are true, authentic or independently timestamped.

## 3. Meta-learning scorecard

Track these dimensions separately; do not collapse them into one opaque score.

| Dimension | Operational measure | Learning question |
|---|---|---|
| Predictive quality | Log-loss, accuracy, calibration | Did predictions improve? |
| Adaptation speed | Observations/time until recovery after shift | How quickly did learning recover? |
| Adaptation cost | Compute, latency, calls, human effort | What did improvement cost? |
| Regret | Cumulative loss against a declared reference | What was sacrificed while adapting? |
| Sample efficiency | Improvement per observation | Did it learn with less data? |
| Robustness | Performance across seeds and shift types | Does the effect survive variation? |
| Generalization | Held-out tasks/domains | Does learning transfer? |
| Calibration | Confidence versus observed correctness | Does it know when it may be wrong? |
| Reproducibility | Independent reruns and artifact integrity | Can another run recover the finding? |
| Data quality | Missingness, duplicates, provenance, drift | Was the learning signal trustworthy? |

Report distributions and uncertainty, not only averages. Predeclare primary metrics and thresholds.

## 4. Lessons from the 18 December 2026 synthetic runs

### PACR v0.4
The drift-aware full variant reported mean log-loss 0.41219 versus 0.45366 for online single, a relative reduction of approximately 9.14%, and beat that baseline in 20/20 seeds.

The first 100 observations after the shift showed the same mean log-loss (1.4312) for drift-aware full and adaptive ensemble. The reported advantage therefore appears in later adaptation, not immediate detection.

**Next learning questions**
1. Measure detection delay separately from post-detection recovery.
2. Ablate one mechanism at a time: drift detection, reset, boost and ensemble.
3. Compare against simpler baselines and tune only on training seeds.
4. Evaluate multiple shift magnitudes, abrupt/gradual shifts and false alarms.
5. Report recovery time, cumulative regret, calibration and compute cost.

### OMEGA10
The synthetic report showed accuracy of 60.82% for the human proxy, 66.49% for IA, 65.84% for human+IA and 71.28% for human+IA+environmental signal. The environmental signal was explicitly part of the synthetic generator.

**Next learning questions**
1. Isolate the incremental contribution of each signal with controlled ablations.
2. Test missing, noisy, delayed and misleading environmental signals.
3. Check whether the combination beats the strongest single component on held-out seeds.
4. Measure calibration, decision cost and error severity, not accuracy alone.
5. Do not interpret a synthetic proxy as evidence about real human performance.

These results support that the tested code and protocols ran under their simulated conditions. They do not establish real-world effectiveness, consciousness, authorship or production readiness.

## 5. Experimental loop

1. **Observe:** define the phenomenon and its context.
2. **Question:** state one falsifiable hypothesis.
3. **Pre-register:** define baseline, primary metric, sample, seeds and stop rule.
4. **Isolate:** change one factor at a time where feasible.
5. **Run:** preserve raw outputs and exact configuration.
6. **Measure:** include effect size, uncertainty, cost and failure cases.
7. **Meta-observe:** determine why the method learned well or poorly.
8. **Update:** change the learning strategy, not the historical record.
9. **Replicate:** test on unseen seeds/tasks or an independent environment.
10. **Decide:** retain, revise, reject or request human review.

## 6. Punto Albedrío and governance

Insert a Punto Albedrío checkpoint before consequential changes to learning policy, data access, external services, spending, deployment or irreversible actions.

The system may recommend an action and explain evidence, uncertainty, expected benefit, cost and risk. It must not grant itself permissions or execute externally consequential changes without the required human authorization.

## 7. Definition of done for a learning improvement

A claimed improvement is accepted only when:

- The hypothesis and primary metric were defined before the confirmatory run.
- The baseline and candidate are compared on equivalent data and conditions.
- Results are repeated on held-out seeds/tasks.
- Effect size, uncertainty, adaptation latency, cost and failure modes are reported.
- Negative and inconclusive results are retained.
- The artifact and code version are traceable.
- Claims are scoped to the evidence level: synthetic, offline real data, supervised pilot, or production.

## 8. Immediate priority

Run a controlled PACR ablation and OMEGA10 signal ablation before adding more complexity. Then validate one narrow use case with authorized, non-sensitive real data and a human-reviewed outcome. Do not optimize a synthetic benchmark at the expense of real-world usefulness.
