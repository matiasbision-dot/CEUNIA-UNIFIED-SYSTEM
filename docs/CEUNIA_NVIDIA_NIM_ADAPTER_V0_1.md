# CEUNIA Ω | NVIDIA NIM adapter v0.1

**Status:** implemented local client with mocked contract tests. No NVIDIA endpoint was contacted.  
**Repository path:** `ceunia_integrations/adapters/nvidia_nim.py`  
**Provider:** NVIDIA NIM  
**Domain:** `CEUNIA_PLATFORM`  
**Purpose:** create a minimal, opt-in integration seam for a future sandbox pilot.

## Official API contract used

NVIDIA documents an OpenAI-compatible chat endpoint at `POST /v1/chat/completions`, a model listing endpoint at `GET /v1/models`, and readiness endpoint at `GET /v1/health/ready`. The exact model identifier is deployment-specific and should be discovered from the target deployment.

- [NVIDIA NIM API reference](https://docs.nvidia.com/nim/large-language-models/reference/api-reference)
- [NVIDIA NIM quickstart](https://docs.nvidia.com/nim/large-language-models/get-started/quickstart)

## Implemented

- Explicit base URL configuration; no implicit discovery or default endpoint.
- HTTPS required for remote hosts; plain HTTP allowed only for loopback development.
- Optional bearer token supplied by the caller; never stored or printed.
- Bounded timeout.
- Readiness check, model listing and bounded non-streaming chat completion.
- Response-shape validation and sanitized transport errors.
- Mocked unit tests; no network calls in the test suite.
- No action at import time and no provider enabled by merely importing the package.

## Not implemented / not claimed

- No NVIDIA account, API key, paid credits, NIM container, GPU, or endpoint provisioned.
- No live sandbox or production request has been made.
- No official NVIDIA partnership, certification, Inception membership or acceptance is implied.
- No cost estimator or billing guard is inferred from token limits. A caller must enforce its own budget and approval policy.
- The client is not yet registered as a complete `ProviderAdapter` for all CEUNIA execution operations; it is a provider-specific transport client.
- NeMo Agent Toolkit and CUDA integration remain separate workstreams.

## Acceptance gate for a real pilot

1. Select a NIM endpoint and model under an explicitly approved NVIDIA account or self-hosted deployment.
2. Verify licensing, data handling, region, retention and billing before use.
3. Store credentials in a secret manager or local environment, never in Git.
4. Run `healthcheck()` and `list_models()` first.
5. Obtain explicit approval and a maximum budget before `chat_completions()`.
6. Record provider/model/version, timestamp, latency, token usage and result hash without logging secrets or unnecessary raw content.
7. Compare against a fixed baseline using the CEUNIA INTER-IA benchmark.
8. Revoke credentials and disable the adapter when the pilot ends.

**Interpretation:** this is a real local code component and a mocked test suite, not a live NVIDIA integration. The next maturity transition is `SANDBOX_CONNECTED`, requiring a real endpoint and auditable evidence.
