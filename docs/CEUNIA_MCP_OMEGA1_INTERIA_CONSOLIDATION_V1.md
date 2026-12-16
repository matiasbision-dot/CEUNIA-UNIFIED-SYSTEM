# CEUNIA MCP Ω1 + INTER-IA | Consolidated integration v1.0

**Status:** implementation branch; local MCP stdio server and contract tests.  
**Base:** `main` at `611cdee8c3cd63836b8fe8876818b748816190c5`.  
**Branch:** `integration/ceunia-mcp-omega1-interia-consolidation-v1`.  
**Scope:** a first real MCP protocol endpoint for local hosts, backed by the existing INTER-IA Ω2 request contract.  
**Boundary:** no external provider is connected and no external action is exposed.

## 1. What was recovered and retained

This implementation consolidates rather than replaces existing work:

- `ceunia/integration/interia_protocol.py`: transport-neutral in-process broker and explicit grants.
- `ceunia/integration/interia_transport.py`: Ω2 MCP/A2A-shaped conformance harness, canonical payload digest, request deadlines, audience/task/resource-bound grants, nonce replay protection and idempotency.
- `ceunia/integration/interia_identity_audit.py`: Ω3 fail-closed read-only identity/audit boundary with injected verifier and audit sink.
- `core/synergy_contracts.py`: provider-neutral MCP/A2A tool and agent contracts plus a local hash-linked trace ledger.

The Ω2 and Ω3 components remain reference implementations. Their in-memory state is not durable across process restarts; the Ω3 verifier is an injected port, not a built-in cryptographic verifier.

## 2. What Ω1 implements

`ceunia/integration/mcp_server_omega1.py` uses the official MCP Python SDK and exposes a local stdio server. It provides four read-only tools:

| Tool | Purpose | Side effects |
|---|---|---|
| `ceunia_status` | Report implementation maturity and connection boundaries | None |
| `ceunia_capabilities` | List declared tools and capabilities | None |
| `ceunia_hash_payload` | Canonical JSON SHA-256 digest | None |
| `ceunia_validate_interia_request` | Validate an Ω2 request envelope and preserve trace fields | None |

The request validator never dispatches a task. No dispatch, write, payment, credential, shell, or provider-mutation tool is registered.

## 3. Run locally

Install the optional MCP runtime:

```bash
python -m pip install -r requirements-mcp.txt
python -m ceunia.integration.mcp_server_omega1
```

Configure an MCP-compatible host to launch the command above as a local stdio server. The server speaks MCP over its standard input/output streams; diagnostic output must remain on stderr through the SDK/runtime.

The core test suite does not require the optional SDK. The dedicated GitHub Actions workflow installs it and exercises an actual SDK client/server initialize and tool-discovery handshake.

## 4. Integration contract

- The MCP endpoint is a protocol adapter, not the CEUNIA decision authority.
- INTER-IA request validation reuses Ω2 canonicalization and digest logic.
- MCP tools are read-only and disabled from dispatch by design.
- Trace, correlation, authorizer, idempotency key, task, resource, schema version and deadline are required in the validated envelope.
- Time values must be ISO-8601 and timezone-aware.
- Punto Albedrío may recommend CONTINUE, TRANSFORM or WAIT; it does not create an execution grant.
- Tool discovery does not imply provider availability or permission to invoke provider operations.

## 5. Security and maturity boundaries

Implemented in this branch:
- Official MCP SDK stdio server.
- MCP initialize and tool discovery handshake test.
- Read-only capability/status tools.
- Canonical payload digest and INTER-IA envelope validation.
- Explicit non-dispatch and non-authorization outputs.
- Dedicated optional-dependency CI workflow.

Not implemented or claimed:
- Hosted HTTP/SSE MCP transport.
- Live OpenAI, Anthropic, Google, NVIDIA, Microsoft, GitHub or other provider connections.
- OAuth/token exchange, cryptographic grant verification or secret vault.
- Durable shared nonce, idempotency, memory or audit storage.
- Multi-tenant identity, rate limiting, distributed cancellation or production observability.
- Write tools, payments, external side effects or autonomous execution.
- Subjective artificial consciousness.

## 6. Next acceptance gates

1. Pass the MCP SDK initialize and tool-discovery handshake in CI.
2. Pass the existing INTER-IA Ω2 and Ω3 contract suites unchanged.
3. Add one provider-specific read-only sandbox adapter with a real identity verifier and durable audit sink.
4. Test revocation, key rotation, rate limits, redaction, timeout and concurrent replay behavior.
5. Obtain independent security and privacy review before enabling any external provider.
6. Keep all side-effect tools absent until authorization is validated at execution time.

A successful local MCP handshake proves protocol-level interoperability with the SDK. It does not prove a live third-party provider integration or production readiness.
