# CEUNIA Ω | Integration Quality Gates v1.0

**Status:** implementation proposal in review; not merged into `main`.  
**Scope:** deterministic, local evaluation of integration and fusion candidates.  
**External effects:** none. This module does not connect providers or execute changes.

## Operating principle

**Integraciones de calidad, optimización eficaz y eficiente.**

A proposed integration is eligible only when it clears every hard quality gate and demonstrates a measurable improvement over a comparable baseline. A high aggregate score cannot compensate for a security, provenance, reliability, or compatibility failure.

## Hard quality gates

| Dimension | Minimum / maximum | Failure behavior |
|---|---:|---|
| Compatibility | >= 0.90 | Block |
| Contract coverage | >= 0.95 | Block |
| Reliability | >= 0.99 | Block |
| Error rate | <= 0.01 | Block |
| Security review | Passed | Block |
| Provenance | Complete | Block |

## Observable outcome comparison

Baseline and candidate measurements must use the same workload and observation window.

- Effectiveness: success rate.
- Efficiency: p95 latency and cost per 1,000 operations.
- At least one metric must improve by more than 1%.
- A regression greater than 5% in any one operational metric blocks eligibility.
- Smaller regressions are visible in the evidence and may be tolerated only when another metric improves and all hard gates pass.
- If no metric improves by more than 1%, the candidate is not eligible.

The quality score is descriptive. Eligibility is determined by the explicit gates, not by averaging away a failed control.

## Punto Albedrío and execution boundary

This evaluator returns evidence, blockers, improvements, and regressions. It does not approve deployment, change a provider configuration, merge a pull request, or authorize external effects. A human decision remains required before material changes.

## Reproducibility

Run locally:

```bash
python -m compileall -q ceunia_integrations
python -m unittest discover -s tests -p 'test_integration_quality_gates.py' -v
python -m unittest discover -s tests -p 'test_connector_contracts.py' -v
python -m unittest discover -s tests -p 'test_cost_controls.py' -v
```

All tests are offline and use synthetic inputs. They demonstrate policy behavior, not production performance or live provider connectivity.

## Next validation

1. Run GitHub Actions on this branch and inspect the complete test result.
2. Review thresholds against CEUNIA's intended operating context before production use.
3. Add real, privacy-safe benchmark evidence only after workload definitions and telemetry consent are established.
4. Keep the change in review until tests, code review, and baseline comparability are confirmed.
