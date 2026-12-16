# CEUNIA INTER-IA Universal Adapter v1

**Status:** executable in-process reference adapter; not a live provider integration.  
**Branch:** `feature/ceunia-interia-universal-adapter-v1`  
**Parent:** CEUNIA Metaintelligence Unification v1.

## Purpose

Define a common message and handoff protocol so independently implemented AIs and tools can exchange typed tasks and results while preserving traceability and explicit authorization.

## Message contract

Every task envelope carries:
- message ID, trace ID and correlation ID;
- sender and recipient agent IDs;
- declared authorizing principal;
- task type and required scope;
- JSON payload, creation timestamp and evidence references.

The receiver returns a result envelope preserving trace, correlation and evidence references. Protocol events record handoff preparation, delivery and completion.

## Authorization boundary

Preparation is non-executing. Delivery requires a separate, explicit, unexpired `ExecutionGrant` whose principal matches the envelope authorizer and whose scopes include the requested scope. A routing or Punto Albedrío recommendation is not an authorization grant.

The reference grant is an in-process data object, not a cryptographic credential. Production deployments must validate grants against an external identity/authorization provider, bind grants to audience, task, resource and nonce, enforce replay protection, and protect transport with authenticated encryption.

## Adapter scope

The current implementation is transport-neutral and in-process. It does not yet call MCP servers, A2A endpoints, external APIs, local applications or model providers. The same envelope can later be mapped to MCP/A2A transports through separately reviewed adapters.

## Required next validation

- Contract compatibility against SYNERGY Ω and Ω-MIP.
- Real transport adapters with provider-specific auth.
- Schema versioning and negotiation.
- Replay/idempotency persistence across restarts.
- Payload size, secret-redaction and data-classification policies.
- Timeout, retry, cancellation and partial-failure semantics.
- Cross-provider benchmark against direct single-agent and no-orchestrator baselines.
- Security review and independent integration tests.

## Evidence boundary

Unit tests demonstrate reference-broker behavior only. They do not demonstrate live multi-provider interoperability, general intelligence, subjective consciousness or production security.
