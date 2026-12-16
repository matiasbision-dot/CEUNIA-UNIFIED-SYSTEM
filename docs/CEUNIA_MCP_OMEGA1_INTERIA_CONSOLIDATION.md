# CEUNIA MCP Ω1 + INTER-IA Consolidation

**Status:** implementation branch; local runtime and MCP tool registration under test.  
**Branch:** `feature/ceunia-global-integration-mcp-omega1-2026-12-16`  
**Base:** `main` at `1fee0deb4a6ea52a33a1729371d22983c293e207`.

## Objective

Expose a small, provider-neutral CEUNIA capability surface through the official
Model Context Protocol Python SDK while preserving INTER-IA's observation,
opportunity assessment, Punto Albedrío recommendation and evidence boundaries.

## Recovered work and provenance

This branch recovers, with source attribution in Git history:

- The deterministic opportunity evaluator and its threshold/safety tests from
  `feature/ceunia-inter-ia-opportunity-prototype-v1`.
- The MCP/A2A transport conformance and read-only identity/audit contracts
  already present on `main`.
- The OpenAI Responses and Anthropic Messages clients from
  `feat/interia-openai-anthropic-adapters-v0-1` were inspected and retained as
  a follow-up integration candidate; they are not silently represented as live
  integrations or copied into this first MCP runtime.
- The trust adapter specification on `ceunia-trust-mcp-demo` explicitly
  describes a capture boundary, not an MCP server implementation.

## MCP tools in Ω1

| Tool | Function | Side effects |
|---|---|---|
| `ceunia_capabilities` | Lists available CEUNIA capabilities and boundaries | None |
| `ceunia_observe` | Hashes a structured JSON observation and records metadata | Local audit event |
| `ceunia_meta_observe` | Adds a metadata-only second-order observation | Local audit event |
| `ceunia_evaluate_opportunity` | Evaluates value, effort, evidence, confidence, risk and reversibility | Local audit event |
| `ceunia_audit_tail` | Reads recent audit metadata | None |
| `ceunia_verify_audit_chain` | Verifies the local SHA-256 chain | None |

The first transport is **stdio only**. No HTTP listener, remote endpoint,
provider API, credential lookup, arbitrary tool execution or external action
is enabled by default.

## INTER-IA decision boundary

The opportunity evaluator returns one of:

- `act`: recommend a separate authorization review;
- `wait`: wait for stronger evidence or risk mitigation;
- `ask`: request missing evidence or clarification;
- `abstain`: stop because the risk gate is not satisfied.

Every result has `execution_authorized=false`. A recommendation is not an
authorization grant and cannot trigger an external action.

## Audit and privacy boundary

The Ω1 runtime retains only:
- payload SHA-256;
- field names and field count;
- opportunity identifier and decision metadata;
- timestamp, sequence and previous/event hashes.

Raw observation values are not retained by the runtime. The hash chain is
bounded and in-memory only. It is not durable storage, a signed identity proof,
a blockchain anchor, or a production-grade tamper-proof audit service.
Capacity exhaustion fails closed instead of silently deleting earlier events.

## Provider integration status

The provider catalogue is empty in this release. The recovered OpenAI and
Anthropic HTTP clients use explicit API keys and mocked tests, but they are not
yet wired into the INTER-IA execution gateway. No provider credentials are
read, no paid API is called, and no live provider claim is made.

Next provider work requires:
1. a common provider protocol and capability negotiation;
2. explicit user authorization and provider-specific credentials;
3. bounded cost, latency, timeout and output limits;
4. privacy and retention controls;
5. mocked contract tests followed by separately authorized live smoke tests;
6. durable audit persistence and independent security review.

## Validation

The branch workflow installs the optional MCP SDK, compiles the package,
runs the INTER-IA decision tests and runtime tests, and constructs the FastMCP
server without starting a transport. Passing those checks demonstrates local
contract behavior and server construction only, not live client interoperability.

## Merge policy

This branch is based on the verified main commit above. It must not modify
`main`, merge existing PRs, publish a production deployment or enable external
provider calls. Any pull request is for review only and requires separate
authorization before merge.
