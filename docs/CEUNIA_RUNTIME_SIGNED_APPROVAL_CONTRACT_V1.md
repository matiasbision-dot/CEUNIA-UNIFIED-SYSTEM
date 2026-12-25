# Runtime Omega: Signed Approval Claim Contract v1

**Status:** implemented as a fail-closed claim schema and verifier boundary; cryptographic backend and runtime integration are not implemented.

## Purpose

Define the exact, versioned authorization statement that must be signed before a provider-side effect can be considered. The claim binds:

- issuer and controller;
- principal;
- one-time approval ID and task ID;
- provider, capability, resource and exact scope;
- issued/expiry timestamps and nonce;
- key ID and schema version;
- SHA-256 digest of the canonical task/payload.

The signing representation is UTF-8 canonical JSON: sorted keys, compact separators, no NaN values. The signature is detached and encoded as base64.

## Implemented

- Strict version and required-field validation.
- Timezone-aware issuance and expiry checks.
- Exact matching of trusted issuer, controller, principal, task, provider, capability, resource, scope and task digest.
- Issuer and controller are mandatory expected values; no unbound issuer/controller path is accepted.
- Signature decoding and mandatory injected verifier.
- Fail-closed behavior when the verifier is absent, rejects, or raises.
- Stable SHA-256 fingerprint of the unsigned claim.
- Unit tests for positive path, issuer/controller mismatches, scope/provider/task mismatches, invalid clock input, expiry, future issue time, invalid signature and verifier outage.

## Explicitly not implemented

The injected verifier is an interface, not a cryptographic implementation. This change does **not** ship Ed25519/ECDSA verification, trusted public-key registry, key provisioning, issuer authentication, durable revocation, key rotation, private-key custody, or any provider integration. The tests inject a deterministic test verifier and do not establish cryptographic security.

The contract does not consume replay identifiers. Required order for a future integrated runtime:

1. Canonicalize task/payload and compute digest.
2. Validate claim fields and exact task/provider/scope binding.
3. Verify detached signature against a trusted, active public key.
4. Atomically consume approval_id and task_id in the durable replay store.
5. Reserve enforceable provider budget and deadline.
6. Invoke provider only after all prior stages succeed.

Any failure aborts before external side effects. Provider adapters unable to enforce declared budgets must reject the request.

## Security constraints

- Never accept a caller-supplied verifier as trusted in production; bind it to a configured trusted key registry.
- Never store private keys in source control, claims, test fixtures or logs.
- Unknown, revoked, expired or rotated keys must fail closed.
- Replay-store failure must abort.
- A signed claim proves that a key signed a statement, not that the statement is true or that its controller is legally authorized.
- Production use requires independent security review, threat modeling, key lifecycle design and operational controls (KMS/HSM, isolation, audit, backup/restore and incident response).

## Reproduction

```bash
python -m unittest tests.test_signed_approval -v
```
