# CEUNIA MCP Ω1 + INTER-IA Consolidation

**Status:** implementation branch; local runtime and MCP tool registration under test.  
**Branch:** `feature/ceunia-global-integration-mcp-omega1-2026-12-16`  
**Base:** `main` at `1fee0deb4a6ea52a33a1729371d22983c293e207`.

## Objective

Expose a small, provider-neutral CEUNIA capability surface through the official Model Context Protocol Python SDK while preserving INTER-IA's observation, opportunity assessment, Punto Albedrío recommendation and evidence boundaries.

## Recovered work and provenance

- Deterministic opportunity evaluator and safety tests recovered from `feature/ceunia-inter-ia-opportunity-prototype-v1`.
- MCP/A2A transport conformance and read-only identity/audit contracts already present on `main`.
- OpenAI Responses and Anthropic Messages clients inspected on `feat/interia-openai-anthropic-adapters-v0-1`; not silently represented as live integrations.
- Trust adapter specification on `ceunia-trust-mcp-demo` is a capture boundary, not an MCP server implementation.

## MCP tools in Ω1

| Tool | Function | Side effects |
|---|---|---|
| `ceunia_capabilities` | Lists capabilities and boundaries | None |
| `ceunia_observe` | Hashes a structured JSON observation | Local audit event |
| `ceunia_meta_observe` | Metadata-only second-order observation | Local audit event |
| `ceunia_evaluate_opportunity` | Evaluates value, effort, evidence, confidence, risk and reversibility | Local audit event |
| `ceunia_audit_tail` | Reads recent audit metadata | None |
| `ceunia_verify_audit_chain` | Verifies local SHA-256 chain | None |

Transport is stdio only. No HTTP listener, provider API, credential lookup, arbitrary tool execution or external action is enabled by default.

## Decision, audit and privacy boundaries

Opportunity results can recommend `act`, `wait`, `ask` or `abstain`; every result has `execution_authorized=false`. The bounded in-memory hash chain stores hashes and decision metadata, not raw payload values. It is not durable storage, signed identity proof, blockchain anchor or production-grade tamper-proof audit service. Capacity exhaustion fails closed.

## Provider status

Provider catalogue is empty. OpenAI and Anthropic clients recovered elsewhere are not wired into this runtime. No credentials are read and no paid API is called. Live integration requires provider contracts, explicit credentials, budgets, privacy controls, tests, human-authorized smoke tests and durable audit.

## Validation boundary

Passing local tests demonstrates contract behavior and server construction, not live client interoperability or production readiness. Any pull request is for review only; merge and deployment require separate authorization.
