# CEUNIA INTER-IA Ω2 | Transport conformance harness

**Status:** executable in-memory conformance harness.  
**Parent:** INTER-IA Ω v1, PR #80.  
**Scope:** MCP/A2A-shaped adapter parity, authorization binding, idempotency and trace preservation.

## What Ω2 adds

- A shared request contract with message, trace and correlation IDs.
- Canonical JSON payload hashing and digest verification.
- Explicit schema-version compatibility checks.
- Separate MCP-shaped and A2A-shaped in-memory adapters using the same dispatch contract.
- Authorization grant binding to the request-declared authorizing principal, adapter audience, task, resource, scope, issue time and expiry.
- Per-adapter nonce replay detection.
- Idempotency-key caching: an exact retry returns the prior response without re-running the handler; reusing the key with a different payload is rejected.
- Deadline and future-created-request enforcement, plus response trace/correlation preservation.

## Execution boundary

Adapters are disabled by default. A local handler is invoked only after the adapter is explicitly enabled and the request, schema, deadline and grant checks pass. The test handlers are deterministic local functions.

This does **not** implement:
- a network MCP client/server or A2A HTTP transport;
- provider discovery, OAuth, signed credentials, cryptographic grant verification or identity proof;
- durable nonce/idempotency storage across processes or restarts;
- TLS/session establishment, secret vaulting, payload redaction or data-loss prevention;
- distributed cancellation, retry backoff, streaming or partial-result semantics.

AuthorizationGrantV2 is a reference data structure, not a security credential. Production authorization must validate issuer signatures and identity, bind principal/audience/task/resource/scope, and persist nonce and idempotency state in a trusted shared store. Hashes provide integrity checks for the represented payload; they do not authenticate its author.

## Validation

The test suite exercises both adapter shapes and the shared contract. It checks default-disabled behavior, schema mismatch, audience/task/resource/scope mismatch, expiry/deadline, nonce replay, idempotent retry, conflicting idempotency reuse, payload digest validation and trace preservation.

The suite is synthetic and local. Passing tests demonstrates contract behavior only, not live cross-provider interoperability, production security, user benefit, autonomy or subjective consciousness.

## Acceptance gate for a future live connector

1. Pin a published MCP or A2A protocol version and pass its external conformance suite.
2. Use a real identity provider and cryptographically verified, audience-bound grants.
3. Persist replay and idempotency state across restarts and concurrent workers.
4. Add transport-level timeout, cancellation, bounded retries and redaction.
5. Run a sandbox integration with a read-only provider before any side-effect capability.
6. Independently review security, privacy, licensing and provider terms.
7. Keep all write or external-side-effect tools disabled until a separate human authorization is validated at execution time.

Punto Albedrío and routing recommendations remain consultative. Neither can issue an execution grant.
