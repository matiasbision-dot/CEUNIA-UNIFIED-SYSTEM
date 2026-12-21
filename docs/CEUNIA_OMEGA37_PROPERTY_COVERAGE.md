# CEUNIA Ω37 — Property Coverage & Evidence Map

**Status:** Draft audit artifact. No implementation coverage is asserted without inspected code or evidence.

Module association means *potential responsibility*, not proof of compliance.

## Coverage map

| Property | Candidate modules / tracks | Evidence needed | Current assessment |
|---|---|---|---|
| DP-01 Human agency & consent | Ω18/Ω19 consent ledgers; Punto Albedrío | Consent checks tested locally; revocation and identity proof absent | Partial implementation; not verified |
| DP-02 Privacy & minimization | PostHog event contract; data schemas; learning-cluster policy | Allowlist and minimization specified; live analytics, full retention/redaction not verified | Partial implementation; not verified |
| DP-03 Provenance & integrity | CER; temporal hash-chain; artifact import; NEOGÉNESIS ledgers | Local integrity tests and source refs; no independent timestamp or identity proof | Implemented/tested locally; not externally verified |
| DP-04 Observed vs simulated | Ω16; Learning Continuum; artifact importer; property gate | Observed/simulated separation and import labels tested locally | Implemented/tested locally; not externally verified |
| DP-05 Uncertainty & abstention | Ω15 governance; Ω16 metaobserver; Punto Albedrío | Fail-closed and abstention paths tested; thresholds are not empirically calibrated | Implemented/tested locally; not externally verified |
| DP-06 Punto Albedrío | NEOGÉNESIS runtime; PA initiative contract; evidence PA demo; Ω18 readiness | Human/AI/hybrid/system attribution, alternatives, consultative decision, explicit no-authorization/no-execution fields; CI run required | Runtime implementation added; test status pending CI; not externally verified |
| DP-07 Bounded/reversible autonomy | Ω15; Ω18; OneClick sandbox | No auto-escalation in these modules; end-to-end rollback not established | Partial implementation; not verified |
| DP-08 Interoperability | INTER-IA adapter; MCP in-memory transport; convergence contracts | Versioned local contracts and adapter tests; no production trust relationship | Implemented/tested locally; not externally verified |
| DP-09 Memory governance | Offline continuity ledger; NEOGÉNESIS runtime | Append-only export and integrity checks; deletion/redaction and consent withdrawal remain absent | Partial implementation; not verified |
| DP-10 Human accountability | Ω15 review flag; Ω18/Ω19 human-review candidates; PA | Review gates exist; authenticated reviewer identity and operational accountability are absent | Partial implementation; not verified |
| DP-11 Adaptive evolution | Ω17; synthetic benchmarks; core regression suite | Paired and regression tests exist; no real-world longitudinal validation | Implemented/tested locally; not externally verified |
| DP-12 Relational consent | Ω19 relational NEOGÉNESIS; INTER-IA | Per-participant consent and no-ranking boundary tested; revocation and encrypted storage absent | Partial implementation; not verified |
| DP-13 Security | Convergence fail-closed gate; PostHog privacy contract; adapter tests | Strict local contracts and privacy rules; full threat model/key management absent | Partial implementation; not verified |
| DP-14 Observability | CER; NEOGÉNESIS event logs; PostHog contract | Local trace/hash export; no live telemetry connection or complete minimization audit | Partial implementation; not verified |

## Evidence status rules

Current evidence anchors include PR #218 (temporal/offline Learning Continuum), #227 (PostHog privacy contract), #231 (artifact import), #232 (evidence + PA demo), #233 (Ω19 singular administrator), #234 (learning-only synthetic ablation), #235 (Ω15–Ω17), and #236 (Ω18–Ω19 relational emergence).

- **Mapped:** candidate module named; no compliance claim.
- **Implemented:** implementation code inspected.
- **Tested:** named tests executed and passed, with run evidence.
- **Verified:** human reviewer evaluated observed evidence against requirement.
- **Blocked:** dependency/evidence gap prevents assessment.

**Snapshot 19-12-2026:** no property is marked VERIFIED. Several supporting module behaviors are implemented and tested locally, while other properties remain partial or only mapped. The coverage labels describe code/test presence, not certification, external validity or system-wide compliance. Architecture references and passing unit tests do not prove that CEUNIA satisfies a property in production.

## Prioritized validation queue

1. DP-01, DP-05, DP-06: consent, uncertainty/abstention, and deliberative action gates.
2. DP-03, DP-04, DP-14: provenance, evidence-type separation, and traceability.
3. DP-02, DP-09, DP-13: privacy, memory governance, and security before real user data.
4. DP-07, DP-10, DP-12: bounded autonomy, accountability, relational consent.
5. DP-08, DP-11: contracts and evolution/regression gates before wider integration.

## Gate

Ω37 is a coverage map, not a release gate or permission grant. It creates no runtime behavior, autonomy, deployment, or policy change. Property promotion requires inspectable implementation, executed tests, evidence references, and human review.
