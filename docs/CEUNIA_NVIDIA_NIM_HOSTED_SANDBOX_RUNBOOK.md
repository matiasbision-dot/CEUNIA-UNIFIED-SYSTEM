# CEUNIA | NVIDIA NIM hosted sandbox connection

**Status:** prepared in a feature branch; not yet connected or externally tested.
**Target:** NVIDIA-hosted NIM API, initially `https://integrate.api.nvidia.com/v1` when that endpoint is enabled for the CEUNIA account.
**Execution boundary:** GitHub Actions environment `nvidia-nim-sandbox`; no production route.

## What this change prepares

- A manual GitHub Actions workflow, not a scheduled or push-triggered workflow.
- A metadata/model discovery operation as the default, with no inference.
- A separate inference path requiring both the dispatch boolean and GitHub Environment approval.
- Secret injection through `NVIDIA_API_KEY`; endpoint through the `NIM_BASE_URL` environment variable.
- HTTPS-only endpoint validation, bounded request timeout, response-body suppression on errors, max 128 completion tokens.
- One synthetic prompt only. Prompt and completion are not persisted; their SHA-256 digests, usage metadata, provider request ID, latency and caller-supplied estimate are written to a metadata-only CER artifact.
- A positive per-run estimate that must not exceed a positive per-run cap.

## GitHub setup required by an owner

1. In repository Settings → Environments, create `nvidia-nim-sandbox`.
2. Add required reviewer(s) / deployment protection to that environment. This approval is the human gate for every run.
3. Add environment secret `NVIDIA_API_KEY`. Never put the key in repository files, workflow inputs, logs, issues or chat.
4. Add environment variable `NIM_BASE_URL` with the NVIDIA-hosted endpoint authorized for the account, for example `https://integrate.api.nvidia.com/v1`.
5. Confirm NVIDIA account access, model entitlement, region, data retention, license and billing terms before any inference.
6. Run workflow with operation `models` first. Verify model IDs and artifact.
7. Only after reviewing access and a conservative estimate, run `inference`, set `allow_inference=true`, choose an exact model ID, supply estimate and cap, and approve the GitHub Environment deployment.

## Safety and limitations

- This is a one-run guard, not a durable monthly spend ledger or billing reconciliation. The estimate is caller-supplied and is not a provider quote. Keep inference disabled until a verified price basis and a durable spend reservation process exist.
- The workflow does not configure the NVIDIA account, create a key, enable credits, or deploy a NIM instance.
- The hosted endpoint may not expose the self-hosted NIM readiness endpoint. `/models` is used as the authenticated connectivity/model-discovery check.
- No prompts/completions are saved in the CER. Provider usage metadata may be absent depending on model/API behavior.
- The existing ProviderAdapter remains a separate local contract. This workflow is a narrow sandbox gateway; it does not silently route CEUNIA production traffic through NVIDIA.
- No inference is performed by adding or merging these files. A workflow dispatch and environment approval are required.

## Acceptance criteria

- [ ] Environment protection and secret configured by repository owner.
- [ ] Models-only workflow succeeds and lists model count.
- [ ] Exact model, entitlement, region/data policy and cost basis reviewed.
- [ ] Inference run separately approved and successful, if authorized.
- [ ] CER artifact inspected; no prompt/completion leakage.
- [ ] Usage and provider billing reconciled before any repeated or commercial use.
