# CEUNIA Ω — Instant Value Integration Playbook v1.0

**Operating target:** first measurable value in the first working session.
**Principle:** maximize useful integrations, minimize time-to-value, never confuse speed with unverified success.

## 1. Instant-success definition

An integration achieves **Instant Value (IV-1)** when, in its first authorized working session, it completes at least one real, non-destructive workflow end to end and produces an inspectable result.

A connection, installed app, API key, green CI badge, or generated specification alone does not qualify.

IV-1 requires:
1. Authorization succeeds with the minimum required scopes.
2. A real request reaches the provider.
3. CEUNIA receives and normalizes the response.
4. The result is visible to the operator or a downstream CEUNIA module.
5. The event is logged with provider, operation, timestamp, correlation ID, environment, and outcome, without logging secrets or unnecessary personal data.
6. A repeat test is safe and does not create duplicate effects.
7. A human can revoke access and understand what was activated.

## 2. Success clock

Measure elapsed time from the moment valid authorization is available, not from the beginning of an external account-registration process.

| Milestone | Target |
|---|---:|
| First authenticated read-only request | Same session |
| First normalized CEUNIA result | Same session |
| First observable event | Same session |
| First repeatable test | Same session |
| First useful workflow for a real user | Within 1 working day |
| First measurable business outcome | Within 7 days, where the use case permits |

Targets are operating goals, not claims of achieved performance. Record actual time and blockers.

## 3. Prioritization score

Score each candidate from 0 to 5 on time-to-first-value, expected impact, reuse, integration readiness, and measurability. Subtract 0 to 5 for implementation effort, recurring cost, data sensitivity/operational risk, and provider lock-in.

Suggested score: (Impact × Reuse × Readiness × Measurability) / (1 + Effort + Cost + Risk).

Use the score to sequence work, not to bypass authorization or hard constraints. Unknown inputs remain unknown; do not invent scores.

## 4. First-value sequence

### A. GitHub — immediate reference workflow
- Read repository metadata, issues, pull requests, commits, and workflow status.
- Normalize results into CEUNIA's event model.
- Generate an evidence-backed repository health snapshot.
- Create a proposed issue or pull request only when requested.
- Do not merge, release, or alter branch protection automatically.

**IV-1 proof:** authenticated repository read plus a CEUNIA-generated status artifact with source links and timestamp.

### B. PostHog — prove observability
- Confirm project identity and environment.
- Send one non-sensitive synthetic test event.
- Verify that the event is actually received and queryable.
- Define event names for activation, workflow completion, failure, latency, and cost.
- Do not send personal or confidential payloads in test events.

**IV-1 proof:** event visible in the intended PostHog project, with a documented event schema.

### C. OpenAI — prove model capability
- Complete secure credential setup outside chat and source control.
- Run one low-cost, non-sensitive test request.
- Capture model, latency, usage metadata where available, and outcome.
- Apply budget limits and default-deny paid operations until explicitly enabled.

**IV-1 proof:** successful authorized test response and usage/cost record.

### D. Microsoft — prove enterprise interoperability
- Start with the smallest useful Graph read-only scope.
- Test access to one explicitly authorized resource.
- Normalize the result and preserve tenant boundaries.
- Expand to Teams, SharePoint, Azure, or Power BI only when a real workflow needs them.

**IV-1 proof:** authorized resource read from the correct tenant and traceable normalized output.

### E. Mercado Pago — prove commercial flow safely
- Implement sandbox checkout, signed webhook verification, replay protection, idempotency, and reconciliation.
- Test approved, rejected, pending, duplicate, expired, and malformed events.
- Production activation is a separate explicit decision.

**IV-1 proof:** complete sandbox lifecycle with reconciliation and duplicate/replay rejection.

## 5. Integration operating modes

Each provider must have an explicit state: candidate, discovered, authorized, connected, tested, active, degraded, or revoked. Never skip states in reporting.

Modes: Discover → Connect → Prove → Activate → Scale → Optimize → Retire. A provider advances only when its current state has evidence.

## 6. Guardrails that accelerate

- Read-only first; write scopes only for a named workflow.
- Sandbox first for payments and irreversible actions.
- Explicit approval for production payments, refunds, external publication, bulk messaging, destructive writes, and paid resource expansion.
- Secret manager or provider secure authorization only; no secrets in chat, notebooks, logs, or Git.
- Webhook signature verification, replay defense, idempotency, tenant isolation, least privilege, rate limits, and persistent budgets.
- Fail closed when identity, scope, environment, signature, or idempotency cannot be verified.
- Punto Albedrío records proceed / defer / ask / abstain decisions and reasons. It does not silently grant new permissions.

## 7. Measurement dashboard

For every adapter, report state and last verified timestamp; time-to-first-value; successful end-to-end workflow count; success rate and failure categories; p50/p95 latency where sample size supports it; cost per successful workflow; incremental value versus manual/no-integration baseline; human intervention rate; duplicate/replay attempts rejected; scope and tenant boundary violations; revocation and recovery readiness.

Do not claim statistical significance from small samples. Label early results as pilot observations.

## 8. 48-hour execution sprint

**Sprint goal:** secure at least two verified, non-destructive first-value workflows, selected from integrations whose authorization is already available.

1. Verify GitHub read access and produce a repository health snapshot.
2. Verify PostHog event ingestion if the user-reported connection is available.
3. Check OpenAI setup state; if authorization is complete, run a bounded test request.
4. If Microsoft authorization is available, test one read-only resource.
5. Open implementation tasks for missing adapter capabilities, each with a measurable acceptance test.
6. Publish a short evidence report: passed, blocked, not attempted, and next action.

If a credential, tenant approval, or user authorization is missing, mark the task blocked and continue with the next ready integration. Never simulate a successful connection.

## 9. Definition of scale

Scale means more verified outcomes per unit of time and cost, across more workflows and tenants, without losing CEUNIA's provider-neutral core, user control and revocability, traceability and provenance, privacy and tenant isolation, and measurable quality and business value.

**Execution maxim:** first value now; repeatable value next; scalable value continuously.
