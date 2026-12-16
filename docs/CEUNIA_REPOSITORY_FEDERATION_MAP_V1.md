# CEUNIA Ω | Repository Federation Map v1

**Review date:** 2026-12-16  
**Purpose:** preserve independent repository provenance while converging on CEUNIA-UNIFIED-SYSTEM as the canonical integration target.

## Repository inventory and disposition

| Repository | Observed content on main | Decision |
|---|---|---|
| CEUNIA-UNIFIED-SYSTEM | Main architecture, tests, integration contracts, experiments and Studio | Canonical integration target |
| Ceunia.-Core | README, small FastAPI wrapper, one-byte core/router placeholders, simple in-memory Memory and MetaPotercia helper | Do not merge wholesale. Extract only after a runnable core, typed contracts, tests, dependency review and license/provenance check |
| Ceunia_router | One-byte app.py and requirements for FastAPI, Uvicorn, OpenAI, Anthropic and NumPy | Empty scaffold. Do not merge code or treat dependencies as active integrations |
| Ceunia | README describes a synthetic 3-6-9 intraday engine; no standalone implementation file was present in the inspected main tree | Preserve as an experimental record. Port the experiment only with source code, reproducible data split, leakage controls, costs and out-of-sample evaluation |
| ceunia-riaas | README-only risk intelligence concept and intended drift/coherence scope | Keep as a specialist product/research track until implementation and tests exist |

## Integration rules

1. Keep the canonical core in CEUNIA-UNIFIED-SYSTEM.
2. Preserve every source repository, branch and commit as provenance; do not delete or rewrite history during convergence.
3. Prefer selective extraction of modules over repository-to-repository bulk merges.
4. Require a source SHA, license/provenance review, dependency inventory, API contract, unit tests and integration tests for every imported component.
5. Keep financial experiments, risk intelligence and product applications in isolated packages until their domain-specific validation is complete.
6. Do not install dependencies or activate provider credentials merely because they appear in a requirements file.
7. A repository link or provider manifest is not evidence of an operational connection or partnership.

## Next repository gates

- **Core:** replace placeholder modules with a minimal runnable implementation and tests before considering selective extraction.
- **Router:** define typed request/response schemas, authorization boundary, provider-neutral routing and failure behavior before implementation.
- **RIAAS:** define threat model, data schema, drift metrics, false-positive/false-negative evaluation and a synthetic baseline.
- **3-6-9 experiment:** recover complete notebook/source, pin data provenance and add chronological train/validation/test separation with cost-aware baselines.

## Acceptance definition

A repository component is considered integrated only when its source commit is pinned, its code is present in the canonical repository, its imports and dependencies are resolved, tests run in CI, contracts are documented, and its maturity level is stated. Until then it remains a linked satellite or candidate.

**Governance:** repository convergence is not an authorization to merge external company repositories, claim vendor partnership, or activate services. CEUNIA's core, permissions, memory policy and Punto Albedrío remain under CEUNIA governance.
