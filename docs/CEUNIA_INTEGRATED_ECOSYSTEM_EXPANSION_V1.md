# CEUNIA Ω — Integrated Ecosystem Expansion Plan v1.0

**Status:** execution plan  
**Scope:** CEUNIA platform integrations and partner ecosystem  
**Principle:** expand capability quickly; preserve core independence; verify every live connection.

## 1. Strategic objective

Turn CEUNIA from a collection of prototypes and specifications into an interoperable operating ecosystem. Integrations must produce usable capabilities: development, intelligence, data, distribution, customer acquisition, payments, analytics, and operations.

CEUNIA remains the orchestration and decision layer. External providers are replaceable capability adapters, not owners of CEUNIA identity, memory, policy, or decision logic.

## 2. Integration portfolio

| Domain | Priority providers | Intended capability | Activation path | Current evidence/status |
|---|---|---|---|---|
| Code and delivery | GitHub | repositories, issues, PRs, CI, release automation | GitHub App / API / Actions | Repository connector available; ecosystem architecture PR #92 merged. |
| AI and agents | OpenAI | model inference, Responses API, agent workflows, tool orchestration | API project and scoped credentials | Architecture specified; API credential setup must be completed by account owner. |
| Enterprise productivity | Microsoft | Graph, Teams, SharePoint, Entra, Azure, Power BI | OAuth app registration and Graph scopes | Architecture specified; tenant authorization and app setup pending. |
| Payments | Mercado Pago | checkout, payment status, refunds, reconciliation, webhooks | Sandbox first, then separately approved production | Contract/domain separation specified; live adapter and credentials pending. |
| Global payments | Stripe | international checkout and billing where commercially appropriate | Connected account and test mode | Candidate connector identified; not connected. |
| Product analytics | PostHog | event capture, funnels, retention, feature flags | Project key, SDK and event validation | User reports connection; repository observability contract is not proof of live event ingestion. |
| Cloud and data | AWS | storage, compute, analytics and event infrastructure | IAM roles, least-privilege policies | Candidate connector identified; not connected. |
| Deployment | Vercel | web app deployment and preview environments | Git integration and project authorization | Candidate connector identified; not connected. |
| Collaboration | Slack / Teams | notifications, workflows, human approvals | OAuth and workspace authorization | Candidate connectors identified; not connected unless separately confirmed. |
| CRM and operations | HubSpot / monday.com | leads, customer lifecycle, task and delivery operations | OAuth and scoped access | Candidate integrations; verify availability and fit before implementation. |
| Marketing data | Windsor.ai / Supermetrics | campaign and channel data normalization | Provider authorization and data mapping | Candidate integrations; not connected. |

A listed provider is an opportunity, not evidence of an active integration. Status must be updated only after a successful authenticated test.

## 3. Delivery waves

### Wave A — Activate the foundation
1. Confirm GitHub repository permissions and CI health.
2. Complete OpenAI project/API setup without exposing keys in chat or source control.
3. Connect Microsoft tenant services needed for the first use case.
4. Verify PostHog ingestion with a real test event and privacy review.
5. Publish one CEUNIA web/API service through a controlled deployment pipeline.

**Exit evidence:** authenticated read-only test, successful CI, event observed in analytics, deployment health check, and an auditable connection manifest.

### Wave B — Deliver commercial capability
1. Implement Mercado Pago sandbox checkout and webhook verification.
2. Add idempotent payment status processing and reconciliation.
3. Evaluate Stripe for international payment needs.
4. Connect CRM to a real CEUNIA/INTER-IA lead-to-delivery workflow.

**Exit evidence:** sandbox transaction lifecycle, verified webhook, duplicate/replay rejection, reconciliation report, and no production charge without explicit approval.

### Wave C — Scale interoperability
1. Add provider adapters behind common contracts.
2. Normalize identity, tenant, event, error, retry, rate-limit, and cost metadata.
3. Add Slack/Teams operational notifications and approval workflows.
4. Add cloud storage/compute only where workload and unit economics justify it.
5. Publish integration templates and developer documentation.

**Exit evidence:** provider can be replaced without rewriting CEUNIA core; adapter contract tests pass; usage and cost are observable.

## 4. Shared integration contract

Every adapter must declare:
- provider and adapter version;
- tenant and environment;
- operation and allowed integration domain;
- required scopes and data sensitivity;
- authorization grant and expiry;
- idempotency behavior;
- rate limits, retry policy and timeout;
- cost model and budget owner;
- event schema and correlation ID;
- secret reference (never secret value);
- audit trail and revocation procedure.

The contract is provider-neutral. Credentials remain in an approved secret manager or provider-managed secure authorization flow.

## 5. Operating policy: fast, not reckless

- Default to read-only scopes for initial activation.
- Expand to write scopes only for a defined use case.
- Use sandbox/test mode before financial or irreversible operations.
- No production payment, refund, email blast, external publication, or destructive data mutation without explicit authorization for that action.
- Never store API keys, OAuth secrets, signing secrets, or access tokens in Git, notebooks, logs, or chat.
- Enforce tenant isolation, domain allowlists, webhook signature verification, replay protection, idempotency, and atomic budget limits.
- Fail closed when authorization, provider identity, environment, or signature cannot be verified.
- Record denied operations as learning signals without weakening controls automatically.

This policy is designed to accelerate integration by making the safe path reusable and predictable, not by adding case-by-case friction.

## 6. CEUNIA orchestration model

**Provider adapters → Common event/data contract → CEUNIA engines → Metaobservador → Punto Albedrío → authorized action → measurement → learning.**

- **Memoria Viva:** retains context, provenance, and version history.
- **Metaobservador:** checks coherence, source quality, uncertainty, cost, and impact across integrations.
- **Punto Albedrío:** evaluates whether to proceed, defer, request authorization, or abstain.
- **COMETA / learning layer:** compares outcomes and updates policies from evidence.
- **INTER-IA:** coordinates specialized agents and external services while preserving attribution and disagreement.

The architecture does not claim subjective machine consciousness. It specifies observable operational capabilities and measurable coevolution.

## 7. Portfolio metrics

Track per provider and per use case:
- activation lead time;
- successful operation rate;
- failure and retry rate;
- authorization denials and policy violations;
- latency and availability;
- cost per successful outcome;
- data freshness and completeness;
- incremental value versus no integration;
- human intervention rate;
- reversibility and recovery time.

A connection is not “integrated” merely because credentials exist. It is integrated when a tested workflow delivers measurable value and can be operated, monitored, and revoked.

## 8. Immediate execution backlog

1. Recheck CI on the latest connector-contract commits.
2. Complete review of PR #100 and the dependent authorization hardening PRs before merging the stack.
3. Add webhook signature verification and replay/idempotency interfaces.
4. Implement an initial GitHub read-only adapter as the first live reference implementation.
5. Complete OpenAI and Microsoft authorization flows with the account owner.
6. Verify PostHog using a test event and document the result.
7. Build Mercado Pago sandbox adapter and lifecycle tests.
8. Add deployment and observability checks to the release pipeline.

## 9. Definition of done

An integration is production-ready only when:
- the adapter implements the shared contract;
- least-privilege authorization is documented;
- automated tests cover success, denial, expiry, retries, duplicates, and provider errors;
- secrets are externally managed;
- observability and cost controls are active;
- rollback/revocation is tested;
- a human-readable runbook exists;
- a real end-to-end test has passed in the intended environment.

**North star:** integrate broadly, activate deliberately, measure honestly, learn continuously.