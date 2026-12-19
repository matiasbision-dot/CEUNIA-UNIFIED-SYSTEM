# CEUNIA COMMAND CENTER Ω — Integration Blueprint v1.0

**Date:** 2026-12-16  
**Status:** implementation blueprint on an isolated branch; no production connectors, credentials, deployments, payments or physical actuators enabled.

## 1. Purpose

Reduce founder/operator load by connecting CEUNIA strategy, code, documentation, tasks, external APIs, MCP servers and evidence into one governed operating loop.

The Command Center is an orchestration layer, not a replacement for GitHub, Notion, Linear, provider APIs or human approval.

## 2. Source-of-truth map

| Domain | System of record | Current evidence | Next connection |
|---|---|---|---|
| Source code, issues, PRs, CI | GitHub | GitHub connector is available in the current ChatGPT workspace; CEUNIA main repository inspected | Branch/PR/Actions workflow and CI evidence |
| Durable knowledge and project docs | Notion | Notion connector is available in the current ChatGPT workspace | CEUNIA workspace index, project databases and decision log |
| Product/API runtime | CEUNIA repository + deployment target | Architecture and readiness kernel documented; no production runtime connection proven | Remote MCP server + REST API gateway |
| Model execution | OpenAI API / other model providers | OpenAI Platform key setup flow initiated; key creation and runtime configuration not verified | Separate dev/staging project, secure secret store, budget limits |
| Work planning | Linear (candidate) | Connection not confirmed | Issues, milestones, owners, dependencies |
| CRM and commercial pipeline | Zoho CRM (candidate) | Connection not confirmed | Leads, opportunities, pilot pipeline |
| Browser navigation | ChatGPT Work / supported browser connector | Capability must be separately enabled/confirmed in product | Authenticated workflows with human approval |
| Observability | PostHog or equivalent | Optional adapter exists in repo; external event receipt not verified | Synthetic staging event and dashboard proof |
| Physical / industrial systems | MAE Connect adapters | Not connected | Simulator-first, then read-only sensors, then supervised actuators |

Never infer that a connector is active from a design document or that an installed ChatGPT app is the same as a CEUNIA server-to-server integration.

## 3. Architecture

`Founder / ChatGPT / Work`
→ `Command Center`
→ `CEUNIA API Gateway`
→ `INTER-IA Orchestrator`
→ `MCP Client + REST Clients`
→ `Provider Adapters`
→ `GitHub / Notion / Linear / CRM / OpenAI / external services`

Cross-cutting services:
- Identity, OAuth scopes, tenant and environment isolation.
- Policy engine and Punto Albedrío approval gate.
- Budget, timeout, rate limit and retry policy.
- Correlation IDs, structured events and CER-compatible evidence.
- Secret manager; never store credentials in Git, prompts, issues or logs.
- Kill switch and revocation for each provider adapter.

## 4. MCP vs API: use both

**MCP** is the standardized agent-facing interface for discovering and invoking tools, reading resources and using reusable prompts. It is the preferred interface for agent interoperability.

**REST APIs / SDKs / webhooks** remain the provider-native integration layer for deterministic business operations, callbacks, transactions and data exchange.

Recommended pattern:
- MCP server exposes CEUNIA capabilities to compatible AI hosts.
- CEUNIA MCP client connects to external MCP servers after allowlist and security review.
- Provider adapters call REST APIs/SDKs directly where that is more reliable or where no suitable MCP server exists.
- Webhooks enter through a verified HTTPS endpoint, with signature validation, replay protection and deduplication.
- Do not wrap every REST endpoint in MCP automatically; expose task-level, typed tools with clear side-effect labels.

## 5. First CEUNIA MCP server surface

### Read-only resources
- `ceunia://status`
- `ceunia://projects`
- `ceunia://integrations/readiness`
- `ceunia://evidence/recent`
- `ceunia://roadmap`

### Tools (read-only first)
- `list_projects()`
- `get_project_status(project_id)`
- `inspect_repository(repo, ref)`
- `list_open_pull_requests(repo)`
- `get_ci_status(repo, ref)`
- `integration_readiness(provider, domain)`
- `search_ceunia_knowledge(query)`
- `create_execution_plan(goal)` (creates a proposal only)

### Tools requiring explicit approval
- `create_github_branch(...)`
- `create_pull_request(...)`
- `create_or_update_task(...)`
- `send_external_message(...)`
- `invoke_provider_action(...)`

### Prohibited without separate authorization and safety review
- Merge to main, production deploy, payments, bookings, deleting repositories/data, credential rotation, public announcements, physical actuation or biological interventions.

## 6. Operating loop

1. Capture a request or opportunity.
2. Resolve it to a project, owner, deliverable and measurable outcome.
3. Search existing code, docs, issues and decisions before creating duplicates.
4. Generate a plan with dependencies, estimates, risks and acceptance criteria.
5. Punto Albedrío classifies: proceed read-only, request approval, defer or abstain.
6. Execute permitted work in an isolated branch or sandbox.
7. Run tests and inspect CI output; distinguish code inspection from test execution.
8. Record commit/PR, evidence, costs, blockers and next action.
9. Update the project board and knowledge base.
10. Produce a concise founder brief: decisions needed, completed work, blockers and next best action.

## 7. Agent roles (logical roles, not claims of 10 separate running agents)

- **Chief of Staff / Meta-Orchestrator:** prioritization, cross-project status, founder brief.
- **Repository Engineer:** code, branches, PRs, tests and CI.
- **Integration Engineer:** MCP, APIs, OAuth, webhooks and provider adapters.
- **Research & Opportunity Analyst:** market, technology and partner research.
- **Product Manager:** requirements, acceptance criteria, roadmap.
- **Commercial Operator:** CRM, leads, pilots, pricing and follow-up drafts.
- **Evidence Auditor:** CER, provenance, reproducibility and claim verification.
- **Security & Privacy Guardian:** scopes, secrets, threat model and revocation.
- **MAE Engineer:** compiler, simulation, CAD and hardware integration.
- **QA / Metaobserver:** regression, metrics, discrepancies and learning.

A role is considered operational only when it has an assigned toolset, scope, task queue, evaluation and recorded outputs.

## 8. Initial implementation sequence

### P0 — Establish the operating spine
- Connect GitHub and Notion as sources of truth.
- Create project index and task schema.
- Define project IDs, status vocabulary, owner, priority, dependencies and acceptance evidence.
- Create weekly/daily founder brief template.

### P1 — Read-only Command Center
- Build CEUNIA API skeleton and MCP server.
- Expose status, project, repository, PR, CI and integration-readiness resources.
- Add authentication, authorization, audit logging and rate limits.
- Add contract tests and local MCP Inspector validation.

### P2 — Controlled write operations
- Branch and PR creation, task updates and documentation updates.
- Explicit approval per external write.
- GitHub Actions test gates; never auto-merge.

### P3 — Model and provider APIs
- Create separate dev/staging OpenAI API project and secret storage.
- Add provider adapters one at a time; test usage, latency, budget and failure behavior.
- Add external MCP servers only after verifying publisher, endpoint, auth, tools and data handling.

### P4 — Commercial and product operations
- Connect Linear or an equivalent task tracker.
- Connect CRM only when a pipeline workflow is defined.
- Build MAE Studio prototype as a product track, not as an unbounded architecture exercise.

### P5 — Observability and continuous operations
- Send synthetic, non-personal staging events.
- Verify receipt in external observability system.
- Add alerting, runbooks, rollback and cost dashboard.

## 9. Acceptance criteria

The Command Center is not considered connected until evidence exists for each individual connector:
- Authenticated identity and exact granted scopes.
- Successful read-only healthcheck.
- A synthetic request/response with correlation ID.
- External-side confirmation where applicable.
- Revocation and failure behavior tested.
- Evidence record without secrets or unnecessary personal data.

For write-capable integrations:
- Explicit human approval.
- Idempotency key and duplicate protection.
- Dry-run or sandbox test.
- Audit record and rollback/reconciliation path.

## 10. Current boundary

This blueprint is a plan committed to an isolated development branch. It does not claim that CEUNIA has a deployed MCP server, that external provider APIs are connected, that an OpenAI API key has been created, or that Linear/CRM integrations are active.
