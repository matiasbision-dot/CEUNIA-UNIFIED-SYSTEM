# CEUNIA Ω — Convergence Kernel v1

**Status:** implementation candidate, isolated branch; not merged or production-ready.  
**Purpose:** provide one shared admission contract between module declarations, requests, Punto Albedrío-style recommendations and INTER-IA execution grants.

## What this kernel does

`ceunia.integration.convergence_kernel` defines:
- `ModuleManifest`: module identity, version, maturity, effects, domains, scopes, schemas and source commit.
- `WorkRequest`: request identity, target module, domain, scope, requester, payload digest and correlation.
- `ExecutionGrant`: a scoped, time-bounded local grant assertion.
- `EvidenceRef`: evidence state and provenance without collapsing UNKNOWN, PROVISIONAL, VERIFIED, NEGATIVE, NULL or INCONCLUSIVE.
- `evaluate_admission`: fail-closed eligibility evaluation that returns a recommendation and never dispatches work.
- `evidence_summary`: preserves the distribution of evidence states.

## Admission policy

1. Invalid schema, timestamps, digests or source commit: REJECT.
2. Disabled module, unsupported domain/scope, or module below TESTED maturity: REJECT by default.
3. PURE module: may be marked dispatch-eligible without execution authority. This is an eligibility result, not execution.
4. Any LOCAL_WRITE, EXTERNAL_READ or EXTERNAL_WRITE effect: WAIT until an explicit grant is supplied.
5. Grant principal, module, scope and validity window must match. Mismatch/expiry: REJECT.
6. A successful result means only that the request passed this local structural gate. It does not execute the module.

## Security boundary and non-claims

The grant object is a local assertion. This kernel does not cryptographically authenticate the issuer, verify provider identity, persist nonce usage, prevent replay across processes, encrypt data, or create a durable audit trail. Production integrations must authenticate grants through a trusted verifier, enforce nonce/idempotency persistence, bind grants to exact request and payload digests, and write audit intent before any side effect.

The kernel has no network, tool, model-provider or external-action calls. It does not replace the INTER-IA broker, the provider identity gateway, the local runtime, CER/Learning Continuum or the temporal offline ledger. It supplies a shared contract they can adopt through separately reviewed adapters.

## Maturity and evidence

The default minimum maturity is TESTED. Maturity is an explicit declaration, not an automatic certification. Evidence states remain distinct; a negative or null result is not discarded or silently promoted. Evidence counts alone do not establish quality or comparability.

## Integration sequence

1. Review this contract and its tests.
2. Add adapters from the universal capability contract (#79) and INTER-IA protocol (#80–#82), preserving their existing APIs.
3. Add a read-only adapter for Learning Continuum/CER (#74), preserving evidence status and provenance.
4. Add a local runtime adapter (#52) only after comparing its event lifecycle and SQLite semantics.
5. Add cross-module tests for grant scope, replay, duplicate requests, disabled modules, unknown evidence and failure recovery.
6. Keep all execution and persistence behind explicit ports and independent security review.

## Adjacent router regression already resolved on current main

The universal capability meta-router previously iterated over the supplied capability iterable twice. A one-shot generator was consumed during scoring and then empty during selected-capability lookup. The integration branch materializes the iterable once and adds a regression test. This is a correctness fix in the existing routing contract, not a change to its scoring weights or authority model.

## Acceptance tests

The accompanying test suite covers pure eligibility, disabled/proposed modules, module/domain/scope mismatch, required grants, principal/module/scope mismatch, expiry, malformed timestamps/commits and distinct evidence states.

CI success, when reported by GitHub Actions, establishes only that these automated tests passed in that run. It is not scientific validation, security certification, external integration or production readiness.
