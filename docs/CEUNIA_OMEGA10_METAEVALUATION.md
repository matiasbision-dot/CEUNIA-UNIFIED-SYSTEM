# CEUNIA Ω10 — Metaevaluación de decisiones

## Purpose
Record and review the quality of a decision after an outcome becomes observable. Ω10 distinguishes the chosen action from the later human-adjudicated outcome.

## Decision record
Captures decision ID, action, objective, evidence IDs, uncertainty, alternatives, rationale, and a mandatory human-review flag.

Supported action labels: OBSERVE, WAIT, CONFIRM, ABSTAIN, ESCALATE, ACT.

## Outcome review
A named reviewer records SUPPORTED, UNSUPPORTED, INCONCLUSIVE, or NOT_APPLICABLE, with evidence IDs and notes. The system checks record identity and basic integrity; it does not decide whether the reviewer is correct.

## Guardrails
- No automatic scalar decision-quality score.
- No causal attribution from outcome alone.
- No model/policy updates, permissions, autonomy changes, or external actions.
- Any future learning candidate requires independent review.
- Inconclusive evidence remains inconclusive.

## Validation status
Code and unit tests are proposed in this draft PR. Passing CI, empirical validity, and operational authorization are not implied.


## Estado y límites
El módulo registra una adjudicación humana y sus referencias; no autentica la identidad del revisor ni demuestra que la decisión causó el resultado. `learning_candidate` es una etiqueta para revisión independiente, no una actualización automática del modelo o la política. No se calcula un score escalar de calidad decisional.
