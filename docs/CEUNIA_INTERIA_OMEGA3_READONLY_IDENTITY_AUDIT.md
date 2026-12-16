# CEUNIA INTER-IA Ω3
## Read-only provider identity and audit boundary

**Status:** reference implementation / synthetic contract tests. Not a production connector.

### Objective
Advance Ω2 transport conformance into a fail-closed observation boundary. A provider read is allowed only when the request, verified identity claims, provider audience, read scope, expiry, nonce, and audit precondition all agree.

### Contract
- Provider operations are allowlisted: `health`, `capabilities`, `describe_resource`.
- No write, delete, arbitrary tool execution, or execution grant is exposed.
- Identity verification is an injected `IdentityVerifier`; missing verifier means deny.
- Audit is an injected `AuditSink`; missing sink means deny.
- The authorization event is appended before the provider handler runs. If that append fails, the handler is not called.
- Request, trace, correlation, provider, principal, operation, resource, response digest, and linked audit hashes are retained in the response/evidence contract.
- The included hash-chain sink is volatile and test-only. Production requires a durable, access-controlled, append-only sink with independent retention and integrity controls.
- Nonces are process-local in this reference implementation. Production requires shared durable replay protection.

### Security boundary
The module does not verify cryptographic signatures itself. The verifier port must validate signature/key rotation, issuer trust, audience, subject, scope, expiry, and revocation using the provider's supported identity standard. Tests use a fake verifier and do not prove cryptographic identity. The gateway is disabled by default.

### Validation
The tests exercise read-only allowlisting, fail-closed defaults, identity claim binding, invalid signatures via a test double, expiry, nonce replay, trace preservation, hash-chain integrity, and audit-store failure before dispatch.

### Not implemented / not claimed
- No live MCP client/server or HTTP A2A transport.
- No real provider credentials, token exchange, signature verification, or external identity proof.
- No durable audit database, cross-process nonce store, vault, TLS, DLP/redaction, or production key management.
- No provider mutation, external action, autonomous execution, or subjective-consciousness claim.

### Next acceptance gate
Before enabling any real provider: select one provider and its identity standard; implement and independently test a cryptographic verifier; implement durable append-only audit and replay storage; add contract tests against a sandbox endpoint; review privacy, data minimization, rate limits, incident handling, and revocation. Keep production enablement off until all gates pass.
