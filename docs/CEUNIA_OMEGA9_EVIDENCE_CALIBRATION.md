# CEUNIA Ω9 — Evidence-based calibration framework

Ω9 creates a transparent comparison framework for candidate confirmation policies. It does **not** tune or select thresholds from synthetic data alone.

## Outputs
- Pareto shortlist: candidates not dominated on false-confirmation rate, delay, wait cost, and confirmation rate.
- Risk-profile ranking: transparent exploratory score with explicit weights.
- Report includes no automatic selection; human review is required.

## Guardrails
- Candidate metrics must be supplied by an audit such as Ω8.
- Scores and Pareto status are decision-support only, not safety proof.
- Weight values encode value judgments.
- Synthetic evidence is not real-world calibration.
- No action, model update, permission change, or autonomy change.

## Suggested risk profiles
- Safety-first: high weight on false confirmations.
- Balanced: moderate weights on false confirmation, delay, wait cost.
- Responsiveness-first: higher weight on detection delay, while retaining a false-confirmation penalty.

Profiles are examples, not preset recommendations. The next validation step is independent review of Ω8's scenario labels, detector behavior, and metrics before using its output in Ω9.


## Estado y límites
Prototipo de calibración sintética y análisis Pareto. Las métricas, los pesos y las preferencias son supuestos explícitos de diseño; no calibran umbrales del mundo real. El resultado es una shortlist y `selected_policy=None`; ninguna política se elige ni ejecuta automáticamente.
