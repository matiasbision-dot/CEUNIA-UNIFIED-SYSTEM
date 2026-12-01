# CEUNIA Ω37 — Property Coverage & Evidence Map

**Status:** Draft audit artifact. No implementation coverage is asserted without inspected code or evidence.

Module association means *potential responsibility*, not proof of compliance.

## Coverage map

| Property | Candidate modules / tracks | Evidence needed | Current assessment |
|---|---|---|---|
| DP-01 Human agency & consent | Punto Albedrío; Club Social.albedrío Ω | Explicit consent, scope, revocation tests | Mapped; not verified |
| DP-02 Privacy & minimization | Memoria Viva; CEUNIA Guard; Club | Data-flow/schema, retention, redaction tests | Mapped; not verified |
| DP-03 Provenance & integrity | CER; Documento Maestro; evidence registry | Source/timestamp integrity and tamper tests | Mapped; not verified |
| DP-04 Observed vs simulated | CER; simulation engine; audit layer | Mixed evidence labeling and export tests | Mapped; not verified |
| DP-05 Uncertainty & abstention | Risk engine; Punto Albedrío; Metaobservador | Boundary tests; abstention trace | Mapped; not verified |
| DP-06 Punto Albedrío | Punto Albedrío; CEUNIA Guard | Negative authorization tests; action-gate traces | Mapped; not verified |
| DP-07 Bounded/reversible autonomy | Autonomy 0–5; Guard; ONECLICK pilot | Scope/permission tests; rollback; no auto-escalation | Mapped; not verified |
| DP-08 Interoperability | Router; MIP-PUMA; module contracts | Versioned schema and compatibility tests | Mapped; not verified |
| DP-09 Memory governance | Memoria Viva; memory governance | Inspect/correct/export/redact and recovery tests | Mapped; not verified |
| DP-10 Human accountability | Guard; Club; operator workflow | Reviewer role, rationale, escalation test | Mapped; not verified |
| DP-11 Adaptive evolution | Learning engine; CEUNIA sobre CEUNIA; Ω audit | Baseline, regression, paired evaluation, rollback | Mapped; not verified |
| DP-12 Relational consent | MULTIVOZ/INTER-IA; Singularidades; Club | Consent/withdrawal/privacy tests; no social scoring | Mapped; not verified |
| DP-13 Security | CEUNIA Guard; router; API | Threat model, auth boundaries, hostile-input tests | Mapped; not verified |
| DP-14 Observability | Metaobservador; CER; audit logs | Trace completeness and minimization audit | Mapped; not verified |

## Evidence status rules

- **Mapped:** candidate module named; no compliance claim.
- **Implemented:** implementation code inspected.
- **Tested:** named tests executed and passed, with run evidence.
- **Verified:** human reviewer evaluated observed evidence against requirement.
- **Blocked:** dependency/evidence gap prevents assessment.

All properties are currently **Mapped / not verified**. Architecture references and drafted tests are not proof of implementation or runtime behavior.

## Prioritized validation queue

1. DP-01, DP-05, DP-06: consent, uncertainty/abstention, and deliberative action gates.
2. DP-03, DP-04, DP-14: provenance, evidence-type separation, and traceability.
3. DP-02, DP-09, DP-13: privacy, memory governance, and security before real user data.
4. DP-07, DP-10, DP-12: bounded autonomy, accountability, relational consent.
5. DP-08, DP-11: contracts and evolution/regression gates before wider integration.

## Gate

Ω37 is a coverage map, not a release gate or permission grant. It creates no runtime behavior, autonomy, deployment, or policy change. Property promotion requires inspectable implementation, executed tests, evidence references, and human review.
