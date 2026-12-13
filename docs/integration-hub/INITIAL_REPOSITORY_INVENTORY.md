# CEUNIA Integration Hub Ω — Initial repository inventory

**Inspection date:** 2026-12-12  
**Scope:** repositories visible to the linked GitHub connection under `matiasbision-dot`  
**Method:** repository listing, default-branch root inspection, selected README/source/license/requirements inspection.  
**Status:** preliminary static inventory, not a security audit or runtime validation.

## Scope and confidence

The linked GitHub connection exposed five repositories owned by `matiasbision-dot`:
- `CEUNIA-UNIFIED-SYSTEM` — current unified platform repository.
- `Ceunia`
- `Ceunia.-Core`
- `Ceunia_router`
- `ceunia-riaas`

This is the set visible through the current connection and owner filter. It is not proof that no other repositories exist under other accounts, organizations, installations, or permissions.

## Findings

| Repository | Observed contents | License evidence | Preliminary disposition |
|---|---|---|---|
| [CEUNIA-UNIFIED-SYSTEM](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM) | Main platform repository; Studio Ω foundation and CI work tracked through PRs | Not assessed in this inventory | Keep as integration control plane and source of truth |
| [Ceunia](https://github.com/matiasbision-dot/Ceunia) | README contains a Python 3-6-9 intraday prototype: feature engine, online linear models, adaptive ensemble, error engine, risk manager and executor | Apache-2.0 LICENSE present | Preserve as a separate experimental domain module. Consider extracting generic multiscale/ensemble concepts only after tests and financial-domain boundaries are reviewed |
| [Ceunia.-Core](https://github.com/matiasbision-dot/Ceunia.-Core) | README describes Router, Judge, Potercia, MetaPotercia and Memory. FastAPI endpoint exists in `ceunia/api.py`; `ceunia/memory.py` is an in-memory list. Inspected `ceunia/core.py` and `ceunia/router.py` are empty. | No LICENSE file observed in inspected root listing | Highest conceptual relevance. Keep as reference; complete, test and clarify licensing before any code reuse or API adapter |
| [Ceunia_router](https://github.com/matiasbision-dot/Ceunia_router) | Root has `app.py` (1 byte, effectively empty) and requirements for FastAPI, Uvicorn, OpenAI, Anthropic and NumPy | No LICENSE file observed in inspected root listing | Defer. Do not connect or install dependencies until implementation, purpose, license and credential model are defined |
| [ceunia-riaas](https://github.com/matiasbision-dot/ceunia-riaas) | README only states “Risk Intelligence API for autonomous decision systems (drift detection, risk control, coherence analysis)” in inspected root listing | No LICENSE file observed in inspected root listing | Investigate later. Description is promising but insufficient evidence of implementation, API contract, tests or license |

## Recommended order

### 1. Keep the unified repository as the control plane
Studio Ω and Integration Hub remain the place where candidates, contracts, test evidence, decisions and rollback plans are recorded. Do not merge repository histories.

### 2. Study `Ceunia.-Core` first
- Confirm ownership and license explicitly.
- Inspect every file and commit history.
- Fill or replace empty core/router modules with tested implementations only after defining contracts.
- Add tests for deterministic behavior, invalid inputs, state isolation and failure handling.
- Compare the implementation with the current CEUNIA CORE / Punto Albedrío specification.
- If it passes, expose a narrow adapter or API contract. Keep it isolated until then.

### 3. Study `ceunia-riaas` second
- Inspect the full tree and history.
- Establish whether the API exists beyond the README.
- Require license, API schema, threat model, test coverage and drift/risk benchmark.
- Consider as a risk-observation service only if it complements rather than duplicates CEUNIA's existing risk and evaluation engines.

### 4. Defer `Ceunia_router`
Its inspected app entrypoint is empty. It should not be integrated in its current state. Reassess only after a clear router contract and provider-neutral credential boundary exist.

### 5. Preserve `Ceunia` as a separate experimental module
The inspected repository is a financial intraday prediction prototype. Keep it separate from the general Studio/Core path. Reuse only generic, independently tested components, with explicit domain boundaries and no production trading execution.

## Hard stops before reuse

- Missing or ambiguous license.
- Unclear authorship/provenance or third-party dependency rights.
- Secrets or credentials committed to source.
- Unbounded data access or provider permissions.
- No tests for failure paths or rollback.
- Claims of operational capability unsupported by reproducible evidence.

## Limitations

This is a static inspection of selected default-branch files and metadata. No code was executed, dependencies were not installed, no external API was called, no credentials were inspected, and no security scan was run. “No LICENSE observed” means none appeared in the inspected root listing; it is not a legal conclusion. Repository size or a README statement is not proof of operational readiness.

## Next measurable milestone

Complete a focused source, license and test audit of `Ceunia.-Core`. Produce:
1. full file inventory and dependency graph;
2. API contract and threat boundary;
3. runnable tests and baseline behavior;
4. gap list against CEUNIA CORE / Punto Albedrío;
5. a go / adapt / defer decision with rollback plan.

Only after this milestone should a pilot adapter be proposed.
