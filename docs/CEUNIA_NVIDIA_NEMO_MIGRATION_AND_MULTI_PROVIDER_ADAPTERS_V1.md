# CEUNIA Ω | NVIDIA NeMo migration and multi-provider adapter plan v1

**Date:** 2026-12-16  
**Status:** architecture decision and local adapter implementation; no external provider connection is claimed.

## 1. Decision: do not anchor CEUNIA to NeMo Agent Toolkit

NVIDIA's current documentation marks NeMo Agent Toolkit deprecated as of October 2026 with end of life at the end of 2026. NVIDIA points users toward three successor product lines:
- **NeMo Relay** for observability, middleware and governance.
- **NeMo Helix** for a unified CLI focused on evaluation, optimization and hardening.
- **NeMo Fabric** for a consistent interface to run agent harnesses and custom agents.

Official references:
- https://docs.nvidia.com/nemo/agent-toolkit/latest/index.html
- https://docs.nvidia.com/nemo/agent-toolkit/latest/quick-start/installing.html

CEUNIA will not add a hard runtime dependency on the deprecated toolkit. The existing NIM inference client remains independently useful because it targets NIM's HTTP API rather than NeMo Agent Toolkit internals.

## 2. Migration posture

| NVIDIA capability | CEUNIA decision | Required proof |
|---|---|---|
| NIM inference microservices | Keep and mature the provider-specific adapter | Real authorized sandbox endpoint, health/model-list, bounded inference, measured usage |
| NeMo Relay | Evaluate as an optional observability/middleware integration | Export/import trace proof, security review, license and deployment-cost review |
| NeMo Helix | Evaluate as an optional evaluation/optimization toolchain | Reproduce CEUNIA benchmark result and compare against current local harness |
| NeMo Fabric | Evaluate as an optional agent runtime adapter | Run same agent contract and tasks without CEUNIA core dependency |
| NeMo Agent Toolkit | Do not adopt for new production dependency; migration/reference only | Preserve useful concepts and remove deprecated package from critical path |

No successor product is assumed to be free, open-source, generally available, or suitable until its current terms, access and cost are checked.

## 3. Provider adapter status

| Provider | Local component | External connection |
|---|---|---|
| NVIDIA NIM | `NvidiaNimClient` | Not connected |
| OpenAI | `OpenAIResponsesClient` | Not connected |
| Anthropic | `AnthropicMessagesClient` | Not connected |

The new OpenAI and Anthropic clients use their native API shapes rather than pretending the APIs are identical. All three remain optional and inert until explicitly instantiated and invoked by an approved caller.

## 4. CEUNIA common control plane

Every provider integration must pass through these gates:
1. Provider and model capability declaration.
2. Data classification and minimization.
3. Domain separation: CEUNIA Platform, ONECLICK, Ecosystem Partners.
4. Human-approved credentials and scopes.
5. Budget and rate limits.
6. Punto Albedrío review for consequential operations.
7. Provider invocation through an isolated adapter.
8. Normalized result and provider metadata.
9. Independent evaluation and provenance event.
10. Revocation and fallback path.

A provider client is not itself an authorization system. The common CEUNIA execution gateway must call `validate_execution` and enforce grant expiration, tenant, domain, scopes, environment, purpose, idempotency and human confirmation before any external action.

## 5. Benchmark protocol

Use one versioned task set across providers. Separate deterministic schema tests from semantic quality evaluation. Record:
- dataset version and SHA-256;
- task ID, model ID and adapter version;
- baseline vs CEUNIA-assisted result;
- correctness, rubric score, citation fidelity and policy compliance;
- latency p50/p95 and retry/failure rate;
- input/output token usage and reconciled cost where available;
- redaction and data-retention profile;
- decision provenance and reviewer.

A provider is promoted only when it beats or complements the baseline on a named workload without violating privacy, cost or safety constraints. No universal model winner is assumed.

## 6. Cost and consent

No API call occurs during import or test execution. No key is read implicitly from the environment by these new clients. The caller must supply a key explicitly. Do not add a payment method, buy credits, enable data sharing or create billable infrastructure as part of this plan. Begin with mock tests and free/local options; use live sandbox only after the user has reviewed the provider's cost and data terms.

## 7. Next engineering gates

- Add provider manifests and contract-level wrappers for the three clients.
- Add response normalization and common telemetry without storing raw sensitive prompts by default.
- Add retries only for idempotent/read-only operations; no automatic retry for side-effecting tools.
- Add circuit breakers, per-provider budget guard and model capability discovery.
- Evaluate NeMo Relay/Helix/Fabric independently with a decision record.
- Run full repository CI and inspect failures before merging.

**Success definition:** interoperable capability exchange with measurable two-way benefit, reversible provider adapters, and CEUNIA retaining its identity, memory governance, authorization and decision control.
