# CEUNIA Runtime Omega: Ed25519 Trust Registry v1

**Status:** implementation proposal in a draft pull request. Not production authorization.

## Purpose

Provide a real Ed25519 signature-verification backend for the signed-approval claim contract. The backend verifies a detached signature using a public key selected by `key_id` from an explicitly trusted registry. It does not create, store, export, or use private keys.

## Registry contract

The JSON document uses schema `ceunia.trusted-ed25519-registry.v1`, version 1, and a `keys` array. Each entry contains:

- `key_id`, `issuer`, and `controller` bindings;
- Base64 raw Ed25519 public key (32 bytes) and SHA-256 fingerprint;
- status `ACTIVE`, `ROTATED`, or `REVOKED`;
- timezone-aware `valid_from`, optional `valid_until`, optional `revoked_at`;
- `successor_key_id` for rotated keys.

Unknown, inactive, revoked, rotated, expired, malformed, fingerprint-mismatched, issuer-mismatched, controller-mismatched, and invalid-signature cases fail closed. A rotated key requires a successor reference and is not accepted for new approvals.

## Trust boundary

The registry is trusted configuration, not self-authenticating data. The deployment must authenticate its source, restrict write access, version and audit changes, and provide atomic distribution. A registry fetched from an untrusted caller or arbitrary repository path is not a trust anchor.

The verifier uses the claim's issuance time to enforce the key validity interval and checks that the claim remains valid at verification time. Its clock is refreshed for each verification unless a fixed clock is explicitly injected for deterministic tests. The verifier instance holds an immutable registry snapshot: revocation takes effect for new verifications only after a refreshed, authenticated registry snapshot is loaded. Deployments must bound cache lifetime and fail closed when refresh/authentication fails. The claim's signed `key_id` must also match the registry lookup key.

## Key lifecycle

1. Provision a public key entry only after out-of-band controller verification.
2. Activate a key with a unique `key_id`, issuer/controller binding, fingerprint, and validity window.
3. Rotate by marking the old entry `ROTATED` and recording a successor key ID; separately provision the successor as `ACTIVE`.
4. Revoke by marking the key `REVOKED`; distribution and cache invalidation must be bounded and monitored.
5. Retain immutable audit history outside this in-memory verifier.

No private key generation, custody, KMS/HSM, signing endpoint, durable registry service, revocation distribution, or key rotation automation is included.

## Required runtime order

1. Canonicalize the task payload and compute its SHA-256 digest.
2. Validate claim structure, time window, and exact task/provider/scope bindings.
3. Verify Ed25519 signature against the trusted registry.
4. Atomically consume approval and task IDs in the durable replay store.
5. Reserve and enforce provider-side budget, deadline, and cancellation.
6. Invoke the provider only after all preceding steps succeed.

Any failure before step 6 must prevent external side effects. Provider adapters without enforceable pre-invoke budgets must reject the task.

## Validation and limits

Tests use ephemeral private keys generated only inside the test process. No private key material is committed or logged. Tests prove code-path behavior for valid signatures, tampering, unknown/revoked/rotated/expired keys, issuer/controller binding, fingerprint integrity, and registry schema versioning. They do not prove production key custody, authenticated registry distribution, runtime wiring, replay integration, provider budget enforcement, or deployment security.

This draft must not be treated as production-ready authorization. Independent review and deployment-specific threat modeling remain required.
