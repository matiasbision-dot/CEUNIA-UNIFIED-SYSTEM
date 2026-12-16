# CEUNIA NVIDIA NIM ProviderAdapter v1

**Status:** implementation branch; provider-neutral contract wrapper with mocked tests.
**Base:** main at 611cdee8c3cd63836b8fe8876818b748816190c5.
**Existing client:** ceunia_integrations/adapters/nvidia_nim.py (PR #147, already merged).
**New adapter:** ceunia_integrations/adapters/nvidia_nim_provider.py.

## What this closes

PR #147 added an opt-in NVIDIA NIM HTTP client with bounded timeouts and HTTPS enforcement for remote endpoints. It did not yet implement the common CEUNIA ProviderAdapter contract. This branch adds that missing seam so NIM can be registered through AdapterRegistry.

## Contract behavior

- Reuses ProviderManifest, AuthorizationGrant, ExecutionRequest, ExecutionResult, EventEnvelope, and AdapterRegistry. The static provider catalogue remains a specification inventory; registering this concrete adapter is a separate runtime action.
- Restricts this adapter manifest to SANDBOX.
- Requires tenant, product, purpose, provider, domain, environment, scope and expiry checks through validate_execution.
- Marks inference as an externally consequential operation requiring explicit request confirmation.
- Runs inference through `validate_budgeted_execution`; paid usage remains blocked by default. A caller must explicitly inject an enabled budget policy and each request must carry a strictly positive, finite cost estimate and user confirmation. Zero, negative, missing, NaN and infinite estimates fail closed. Estimates remain caller-supplied and are not independently verified against NVIDIA pricing. Cost and monthly-spend values are caller-supplied estimates/snapshots, not provider billing receipts; the caller must refresh spend state after each operation. This adapter does not claim durable or cross-process budget accounting.
- Returns provider output to the caller in ExecutionResult.output; it does not persist prompts or completions.
- Local revoke() denies the exact grant in this adapter instance. It does not revoke an upstream NVIDIA credential.
- The no-argument protocol healthcheck() reports local configuration only. A remote health check requires a scoped nim.health request through execute().
- Event normalization accepts caller-supplied metadata and returns a payload hash only; it does not claim NVIDIA webhook support.

## Not implemented / not claimed

- No live NVIDIA endpoint, API key, GPU, account, NIM deployment or billing was used.
- No OAuth/secret-manager integration or cryptographic grant signature verification.
- Local revocation state is process-local, not a durable shared denylist or upstream token revocation.
- No production approval, provider certification, NVIDIA partnership or external interoperability claim.
- No NeMo Agent Toolkit or CUDA integration is implied; those remain separate workstreams.

## Validation

The dedicated unit tests use an injected fake client and verify:
- registry registration and sandbox-only manifest;
- local healthcheck versus grant-gated remote healthcheck;
- explicit confirmation and fail-closed budget policy;
- missing estimate, expired grant, insufficient scope and monthly budget rejection before network calls;
- successful mocked inference and response handoff;
- local grant revocation;
- metadata-only event normalization and timezone validation.

A green test suite demonstrates the local contract only. A real sandbox transition still requires approved credentials, endpoint, data policy, spending cap, external healthcheck evidence and a reproducible CER record.
