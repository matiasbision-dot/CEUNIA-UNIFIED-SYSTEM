# CEUNIA Ω | Global Provider Adapter Architecture v1.0

**Status:** proposal / implementation blueprint  
**Scope:** NVIDIA, Anthropic, DeepSeek, Microsoft Azure, GitHub Copilot, Apple platforms and cloud-neutral infrastructure.  
**Principle:** CEUNIA owns orchestration, memory policy, provenance, evaluation and Punto Albedrío. Providers supply replaceable capabilities; none becomes the system's identity or sole point of failure.

## 1. Target architecture

`CEUNIA Core -> Capability Registry -> Provider Adapters -> Evaluation & Observability`

Core responsibilities:
- Intent normalization and task classification.
- Model/provider selection based on measured quality, latency, cost, privacy and availability.
- Memory access through explicit scopes; provider calls receive only the minimum context required.
- Punto Albedrío (PA) before consequential external actions. PA may recommend; it does not silently authorize payments, publication, deletion, deployment or data export.
- Provenance envelope for every run: provider, model/version, endpoint region, timestamp, prompt/template version, input/output hashes where lawful, latency, token/cost estimate, evaluation outcome and fallback reason.
- Human approval for credentials, account linking, production deployment and financial operations.

## 2. Provider integration matrix

| Provider / surface | Capability to integrate | Adapter approach | Initial state |
|---|---|---|---|
| NVIDIA NIM / CUDA-X | GPU-accelerated inference, multimodal and specialized microservices; self-hosted or hosted endpoints | REST/OpenAPI adapter; deployment profile for container/Kubernetes; benchmark latency/throughput | Candidate; requires NVIDIA developer account or authorized endpoint/infrastructure |
| Anthropic Claude | Reasoning, coding, long-context and managed agent workflows | Native Messages API adapter; SDK/streaming; tool-use mapping; explicit provider-specific feature flags | Candidate; requires Claude Console credentials and plan |
| DeepSeek | Cost/quality alternative for text and coding workloads | OpenAI-compatible adapter with DeepSeek base URL; separate model IDs, limits and policy profile | Candidate; requires API key and benchmark |
| Microsoft Azure AI Foundry | Managed model catalog, enterprise identity/network controls and Azure deployment | Azure adapter with managed identity/Key Vault where deployed; region and data-residency policy | Candidate; requires Azure subscription and permissions |
| GitHub Copilot | Coding workflow, repository context and developer productivity | GitHub-native workflow integration, Actions, PR checks and supported Copilot extensions/agent interfaces; do not treat Copilot as a generic inference endpoint | GitHub connected; Copilot entitlement/API capabilities must be verified |
| Apple / Macintosh | Native macOS/iOS client, local workflows, device integration and distribution | Swift/SwiftUI client, app intents/Shortcuts where appropriate, secure HTTPS API to CEUNIA; optional local inference only on supported hardware | Design target; requires Apple developer account/device testing for distribution |
| Cloud-neutral runtime | Hosting, jobs, queues, secrets, storage and deployment portability | Container-first services, OpenTelemetry, Terraform/IaC, provider-neutral contracts | Candidate; choose after workload and cost test |

## 3. Common adapter contract

Every adapter must implement:
- `capabilities()`: declared modalities, context limits, tool support, streaming, regions and constraints.
- `health()`: availability, rate-limit state and circuit-breaker status.
- `invoke(request)`: normalized request and normalized response, retaining provider metadata.
- `estimate_cost(request)`: estimate only; reconcile with provider billing when available.
- `cancel(run_id)`: cancellation where supported.
- `redact(payload, policy)`: remove secrets and disallowed personal data before transmission.

Normalized request fields: `task_id`, `task_type`, `messages`, `tools`, `output_schema`, `privacy_tier`, `deadline_ms`, `budget_limit`, `required_region`, `trace_id`.

Normalized response fields: `provider`, `model`, `content`, `tool_calls`, `usage`, `latency_ms`, `finish_reason`, `provider_request_id`, `errors`, `provenance`.

Provider-specific features remain explicit. Do not flatten incompatible tool, image, audio or reasoning semantics into false equivalence.

## 4. Routing and evaluation

Use a task-specific router, not a universal winner:
1. Enforce privacy, region, budget and capability constraints.
2. Select eligible providers.
3. Run a low-risk benchmark or shadow comparison where permitted.
4. Score task quality, factuality, reproducibility, latency, cost and failure rate.
5. Apply fallback only when policy permits; preserve the reason and original failure.
6. Re-evaluate after model/provider version changes.

Minimum benchmark suite:
- CEUNIA semantic interpretation and ambiguity resolution.
- Code generation plus tests and patch correctness.
- Long-context retrieval with citation/provenance checks.
- Structured extraction and schema adherence.
- Multilingual Spanish (Argentina) quality.
- Tool-use correctness and refusal/permission boundaries.
- Cost per successful task, p50/p95 latency, timeout and fallback rates.

No provider is promoted based on a single demo or vendor benchmark. Compare against the best current CEUNIA baseline using the same dataset, prompt, budget and evaluation rubric.

## 5. Security and operational boundaries

- Store API keys only in a secret manager or deployment environment; never commit secrets or paste them into chat.
- Use separate development, staging and production credentials.
- Least-privilege scopes, rotation, audit logs and per-provider spend caps.
- Treat model output as untrusted input. Validate tool arguments and outputs at the boundary.
- Do not transmit CEUNIA's full memory by default. Use task-scoped context and data minimization.
- Keep CEUNIA and ONECLICK domains, credentials, budgets and operation allowlists isolated.
- External side effects require explicit authorization; PA records the recommendation and decision but does not grant authority.
- Provider outage must not corrupt memory or block unrelated local workflows.

## 6. Delivery sequence

**Phase A — contracts and baselines**
- Add provider-neutral adapter interface and capability registry.
- Add mocked contract tests, redaction tests, cost/latency telemetry and provider failure simulations.
- Establish reproducible baseline datasets and quality gates.

**Phase B — low-friction model adapters**
- Implement DeepSeek and Anthropic adapters behind feature flags.
- Add NVIDIA hosted NIM prototype endpoint; compare hosted vs self-hosted economics before deployment.
- No production traffic until credentials, terms, privacy and benchmark gates pass.

**Phase C — Microsoft and cloud runtime**
- Prototype Azure AI Foundry and secret management in a non-production environment.
- Compare Railway and Azure deployment options against portability, observability, data location, cost and operational burden.
- Select runtime only after a measured workload test.

**Phase D — developer and device surfaces**
- Strengthen GitHub Actions, PR quality gates and supported Copilot workflow surfaces.
- Build a macOS/iOS client shell that uses CEUNIA APIs; keep device UI separate from core logic.
- Test signing, permissions, privacy disclosures and device compatibility before distribution.

## 7. Acceptance gates

A provider adapter is **specified** when its contract and threat model exist; **implemented** when code and tests pass; **connected** when authenticated against a real provider; **validated** when reproducible evaluations meet the agreed threshold; **production** only after operational, privacy, cost and authorization gates pass.

Required tests:
- Contract conformance and schema validation.
- Secret redaction and no-secret-in-logs checks.
- Provider timeout, rate-limit, malformed response and outage handling.
- Circuit breaker and deterministic fallback tests.
- Budget and region policy enforcement.
- PA boundary tests for consequential actions.
- Reproducible quality comparison and regression gates.

## 8. First implementation tickets

1. `PROV-01` Provider-neutral adapter protocol and capability registry.
2. `PROV-02` DeepSeek adapter plus contract tests.
3. `PROV-03` Anthropic Messages adapter plus tool mapping tests.
4. `PROV-04` NVIDIA NIM endpoint adapter and GPU deployment evaluation.
5. `PROV-05` Azure AI Foundry adapter and secret-management design.
6. `PROV-06` GitHub Copilot workflow capability audit and supported integration path.
7. `PROV-07` macOS/iOS client architecture and API boundary.
8. `PROV-08` Shared benchmark harness, cost ledger and provider comparison dashboard.

**Non-claim:** this document does not assert that NVIDIA, Anthropic, DeepSeek, Microsoft, Apple or GitHub has partnered with CEUNIA, endorsed it, or granted production access. It defines a testable integration path.
