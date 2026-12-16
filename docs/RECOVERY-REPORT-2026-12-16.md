# CEUNIA CI recovery and Pages preflight report

**Date:** 2026-12-16  
**Repository:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Base:** current `main` including recursive meta-observation v0.1 and META-CODE Colab notebook  
**Work branch:** `fix/ci-dependency-recovery-v2`  
**Status:** core recovery and repository-wide action modernization passed; PR-only Pages artifact validation has been added and awaits its own CI cycle. Not merged or deployed.

## Context and root cause

The earlier core workflow failed because `tests/test_ceunia_meta_code_omega.py` imports `ceunia_meta_code_omega.py`, which imports NumPy, while the core workflow did not declare/install that dependency. The original failure run was `49870449130`.

Since then, `main` independently received a direct `pip install numpy` correction. This recovery branch is based on that newer main revision and replaces the one-off install with a shared bounded dependency file so core and focused META-CODE workflows use the same dependency contract.

## Changes in this recovery branch

1. Add `requirements-ci.txt` with `numpy>=1.24,<3`.
2. Update core and META-CODE workflows to install the shared requirements and run `pip check`; remove the nonexistent `commercial` compile path.
3. Add Pages artifact preflight checks for the ONECLICK root page and CEUNIA Studio entrypoints.
4. Split Pages validation from deployment: pull requests assemble and upload the Pages artifact for verification, while the deployment job is explicitly skipped on pull requests and runs only for main-branch pushes or manual dispatch.
5. Modernize all 12 repository GitHub Actions workflows to current major releases of checkout/setup-python/setup-node/upload-artifact and Pages actions where applicable, using Node.js 24-compatible releases.
6. Preserve the newer main-branch work, including recursive meta-observation v0.1, its tests/documentation, and the pinned META-CODE Colab notebook. This branch does not duplicate or overwrite those files.

## Verification evidence

On the revision before adding PR-only Pages artifact validation, all **11/11** triggered pull-request checks passed:

- Core workflow: **431 Python unit tests passed**, including recursive meta-observation tests.
- META-CODE Ω: 2 focused unit tests passed; **6/6 smoke validations passed**; report and six-event CER chain valid.
- Quality gates, connector contracts, agent framework, provider contracts, INTER-IA, transport conformance, identity audit, PostHog and meta-intelligence unit tests: all passed.
- JavaScript syntax, Python compilation, CEUNIA/ONECLICK synthetic rehearsals and Omega10 benchmark: passed.
- Two synthetic JSON reports were uploaded as workflow artifacts.
- Reviewed all 11 job logs from that cycle: no Node.js 20 action-runtime deprecation warnings and no `punycode` deprecation warnings.

The PR-only Pages validation job was added after that 11/11 cycle and must complete a fresh run before its preflight can be marked verified.

## Verification still required

- Confirm all checks pass on the latest PR head, including the new `validate-site` Pages artifact job.
- Confirm the Pages deploy job is skipped on pull requests.
- After merge approval, run Pages deployment from `main`, then verify ONECLICK and Studio over HTTP and in desktop/mobile browsers, including asset paths, navigation, service-worker scope and offline behavior.

## Safeguards and product boundaries

- This branch is based on the latest main revision at creation; it preserves its newer commits.
- No merge to `main` has been performed.
- No Pages deployment has been triggered.
- No payment, merchant, external provider, or autonomous-agent execution has been activated.
- CEUNIA Studio currently uses browser-local storage; this does not provide server persistence, authentication, or cross-device synchronization.
- A local SHA-256 chain detects content alteration but does not independently prove identity, authorship, truth, or trusted time.
- ONECLICK remains a demonstration until its provider, payment, operational and human-confirmation boundaries are implemented and separately validated.
