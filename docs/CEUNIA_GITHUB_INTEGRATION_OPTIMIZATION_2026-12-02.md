# CEUNIA — GitHub optimization and integration roadmap

**Cut-off:** 2026-12-02  
**Repository:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Default branch:** `main`  
**Status:** audit and proposed integration roadmap; no external service is represented as connected.

## 1. Current repository facts observed

- Repository is public, active, not archived, and the default branch is `main`.
- The connected GitHub app has admin, maintain, push, pull, and triage permissions on this repository.
- Two workflows are present on `main`:
  - `.github/workflows/ceunia-core-tests.yml`: Python 3.11 compile check, unittest discovery, ONECLICK sandbox/intake/proposal/confirmation/memory/merchant-boundary demonstrations, living-data and economic-trial demonstrations, and two synthetic experiment protocols. It uploads two JSON artifacts.
  - `.github/workflows/deploy-oneclick-pages.yml`: deploys the `ONECLICK/` directory to GitHub Pages on manual dispatch or changes to `ONECLICK/**` on `main`.
- The current workflow uses major-version action tags (`@v4`, `@v5`); pinning to full commit SHAs and automated update review are hardening opportunities.
- The repository has no root `pyproject.toml`, `requirements.txt`, or `package.json` at this audit point. Avoid adding runtime dependencies until the packaging strategy is explicit.
- Existing CEUNIA core and ONECLICK provider contracts are deliberately fail-closed. Demo adapters are sandbox fixtures, not real providers.

## 2. Integration inventory and gaps

| Domain | Existing evidence in repository | Missing before production | Priority |
|---|---|---|---|
| GitHub source control | Repository, PR workflow, two Actions workflows | Reduce chained PR topology; required checks and branch protection review | P0 |
| CI / test automation | Core workflow runs tests, demos, synthetic protocols and uploads artifacts | Execute/verify all active PR heads; pin Actions; coverage and security checks | P0 |
| ONECLICK web publication | GitHub Pages deployment workflow | Confirm Pages environment and successful live deployment; browser smoke test | P0 |
| Backend hosting | Platform architecture describes service boundary; no live host evidenced | Select one host (Render or Railway) and deploy a minimal health-checked API | P1 |
| Database / identity | SQLite local ledger and guarded consent interfaces | Managed PostgreSQL, auth, row-level access, backups, retention and deletion controls | P1 |
| Product analytics / observability | Metaobserver and trace contracts are design tracks | Event schema, error monitoring, product funnel, consent-aware analytics and alerting | P1 |
| Payments | Execution boundary and economic trial contract | Argentina-first provider selection (evaluate Mercado Pago directly); sandbox, webhook verification, idempotency, refunds and reconciliation | P1 |
| Merchant / delivery APIs | Typed merchant adapter contract; DemoAdapter sandbox | Identify local providers, official API access, commercial authorization, catalog/price freshness and end-to-end tests | P1 |
| Model providers | Architecture supports interchangeable model adapters conceptually | Versioned adapter contracts, secret management, budgets, evaluation and fallback tests | P2 |
| Voice / messaging | ONECLICK text and browser speech prototype | Explicit channel/provider selection, consent, reliability and retention policy | P2 |

## 3. Recommended integration choices

These are candidate services, not current connections or endorsements.

1. **Backend: choose Render OR Railway for the first pilot.** Do not operate both initially. Deploy one small API with health check, structured logs, environment-based secrets, bounded timeouts and a staging environment.
2. **Data and identity: evaluate Supabase.** Use managed Postgres and authentication only after defining user/tenant boundaries, row-level security, retention, export and deletion. Keep the local SQLite adapter for deterministic tests.
3. **Product analytics: evaluate PostHog.** Track funnel events such as intent received, proposal shown, confirmation accepted/declined, provider response and reconciled outcome. Do not send raw prompts, precise location, payment details or personal data by default.
4. **Payments: evaluate Mercado Pago directly for Argentina.** The plugin directory search did not surface a Mercado Pago integration. Stripe is available as a candidate connector, but it should not be assumed to replace a locally suitable payment provider. Keep payment capture separate from order acceptance and fulfillment.
5. **Frontend hosting: retain GitHub Pages for the current static ONECLICK demo.** Consider Vercel only if a richer frontend build or server-side functions justify it.
6. **Error monitoring: add a dedicated error-monitoring service only after the API exists.** PostHog may cover basic product/error analytics; a specialized service can be assessed later if operational needs require it.

## 4. Integration contract required for every provider

Before an adapter can move beyond sandbox, record:

- provider legal/business identity, official documentation URL and region;
- exact operations and API version supported;
- authentication method and secret owner (never commit credentials);
- data fields, purpose, consent scope and retention;
- price, fees, currency, availability and quote expiry;
- idempotency behavior and duplicate-request guarantees;
- timeouts, retries, rate limits and error mapping;
- cancellation, refund and reconciliation semantics;
- sandbox evidence and separately recorded production evidence;
- named reviewer and explicit authorization for production enablement.

A provider name, plugin listing or API documentation is not evidence of a commercial agreement, working credentials, regional coverage or a verified production integration.

## 5. GitHub maintenance plan

### P0 — stabilize before adding more feature branches
- Pause new chained feature PRs while the active queue is triaged.
- Group PRs by dependency chain; inspect diffs, tests and merge base.
- Choose one integration sequence and avoid merging descendants before ancestors.
- Rebase/rebuild only after preserving the original branch and recording the new base.
- Require the core test workflow on PRs to `main`; verify required-check names before enabling branch protection.
- Add a lightweight repository index and PR template with scope, evidence state, tests run, security/privacy impact and rollback.

### P1 — supply-chain and quality gates
- Pin third-party GitHub Actions to full commit SHAs; use Dependabot for Actions updates.
- Add secret scanning and dependency review where applicable; do not introduce package manifests just to satisfy a scanner.
- Add a security-focused test job for consent, authorization, idempotency and fail-closed behavior.
- Keep synthetic benchmark artifacts labeled synthetic; never treat CI success as external validation.
- Add deployment smoke tests for the published static site.

### P2 — operational integration
- Deploy a minimal API to one selected host.
- Add managed database and authentication only after tenancy and privacy design.
- Add product analytics with data minimization.
- Integrate one provider in sandbox, then conduct a supervised end-to-end pilot.
- Enable production actions only after provider authorization, real evidence, human approval and rollback/reconciliation procedures.

## 6. Suggested initial architecture

```text
ONECLICK web / voice
        |
        v
CEUNIA API (one host, staging + production)
        |
        +--> Intent + proposal
        +--> Punto Albedrío / consent / authorization
        +--> Provider registry + adapter contracts
        |
        +--> Supabase (optional managed Postgres + Auth)
        +--> Model adapter(s), scoped and budgeted
        +--> Provider adapter (sandbox first)
        |
        +--> Outcome ledger + reconciliation
        +--> PostHog (minimal consent-aware events)
        |
        v
GitHub Actions: tests -> review -> deploy -> smoke test
```

The architecture remains modular, but the first production pilot should use one host, one database, one payment path and one merchant/provider path. Reduce moving parts until the first outcome is measured.

## 7. Acceptance criteria for calling an integration verified

- Credentials are stored outside Git and scoped to least privilege.
- Sandbox tests pass with captured run identifiers and redacted logs.
- Negative tests prove missing consent, expired proposals, wrong amounts, duplicate idempotency keys and malformed provider receipts fail closed.
- A supervised end-to-end test records provider acceptance and final outcome.
- Reconciliation handles timeout/unknown outcomes without blind resubmission.
- Privacy, retention, export/deletion and incident ownership are documented.
- Production status is reviewed and approved by a human; no automatic promotion from sandbox.

## 8. Current conclusion

CEUNIA already has a useful GitHub Actions foundation and clear adapter boundaries. The largest integration gap is not another AI model: it is the bridge from sandbox interfaces to one authorized, measurable service operation. The recommended order is **GitHub consolidation → verified static publication → one backend → governed database/auth → one Argentina-ready payment path → one authorized merchant/provider → measured pilot**.

No external service, payment provider, merchant, production API or deployment is claimed connected by this document.
