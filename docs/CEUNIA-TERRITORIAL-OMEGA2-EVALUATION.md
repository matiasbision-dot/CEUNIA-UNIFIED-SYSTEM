# CEUNIA TERRITORIAL Ω2: paired evaluation of Punto Albedrío

## Objective

Move Territorial Ω1 beyond descriptive decision counts by comparing four policies against a predeclared synthetic reference rule. Every arm receives the same scenario set within each seed. The protocol reports decision accuracy, error types, cooperation recall, simulated latency and paired uncertainty.

## Experimental arms

1. **Baseline:** applies permission, risk and capacity gates, then continues.
2. **Punto Albedrío:** adds the Ω1-style confidence gate and interest-based cooperation.
3. **PA + uncertainty:** adds a declared uncertainty score combining confidence and information completeness.
4. **PA + counterfactual:** adds a transparent, illustrative loss comparison among feasible actions.

Hard constraints are invariant across all arms: missing permission or risk at/above 0.75 yields STOP; insufficient capacity yields WAIT.

## Synthetic reference rule

The oracle is fixed before evaluation:
- STOP when permission is absent or risk is at least 0.75.
- WAIT when capacity is insufficient or the hidden synthetic uncertainty state is at least 0.48.
- COOPERATE when the activity does not match the agent's interests.
- CONTINUE otherwise.

The oracle's uncertainty state is hidden from the policies. Policies receive only noisy observable proxies: confidence and information completeness. This reduces direct formula leakage, while preserving a deliberately synthetic and simplified relationship. The oracle is a software test reference, not truth about human preferences or social outcomes, and results do not establish external validity.

## Design and reporting

- Default: 20 independent seeds × 500 scenarios = 10,000 paired scenarios.
- Each seed generates one scenario set; all four arms are scored against the same set and oracle labels. Hidden uncertainty is generated first; confidence and information completeness are noisy observations of it.
- Primary metric: exact action accuracy.
- Secondary metrics: false CONTINUE among oracle STOP/WAIT cases, unnecessary WAIT, false STOP, cooperation recall and illustrative latency.
- Paired accuracy differences are calculated at seed level; percentile bootstrap 95% intervals are reported.
- A content SHA-256 is included in the JSON report for integrity checking.

## Run

```bash
python -m unittest discover -s tests -p 'test_territorial_omega2_evaluation.py' -v
python -m experiments.territorial_omega2_evaluation
```

The command writes a JSON report to `/tmp/ceunia_territorial_omega2_report.json` by default. The report contains all aggregate results, paired intervals, protocol metadata and limitations.

## Evidence boundary

**SYNTHETIC_ONLY.** No human participants, personal data, GPS, real territories, external services or real-world actions are used. Simulated latency is not wall-clock latency. This experiment cannot demonstrate social benefit, consciousness, real autonomy or causal impact. A later field study would require independent outcome criteria, consent, privacy review, safety controls and ethics approval where applicable.

## Interpretation rule

Do not declare an arm superior merely because its point estimate is higher. Inspect the paired interval, error profile, assumptions and cost. If the interval includes zero, report the result as inconclusive. Even if it excludes zero, the claim remains limited to this synthetic generator and oracle.
