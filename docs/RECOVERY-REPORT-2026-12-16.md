# CEUNIA CI recovery and Pages preflight report

**Date:** 2026-12-16  
**Repository:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Base:** current `main` including recursive meta-observation v0.1 and META-CODE Colab notebook  
**Work branch:** `fix/ci-dependency-recovery-v2`  
**Status:** prepared for fresh pull-request CI; not merged and not deployed.

## Context and root cause

The earlier core workflow failed because `tests/test_ceunia_meta_code_omega.py` imports `ceunia_meta_code_omega.py`, which imports NumPy, while the core workflow did not declare/install that dependency. The original failure run was `49870449130`.

Since then, `main` independently received a direct `pip install numpy` correction. This recovery branch is based on that newer main revision and replaces the one-off install with a shared bounded dependency file so core and focused META-CODE workflows use the same dependency contract.

## Changes in this recovery branch

1. Add `requirements-ci.txt` with `numpy>=1.24,<3`.
2. Update the core workflow to install the shared requirements, run `pip check`, remove the nonexistent `commercial` compile path, and use current major versions of GitHub Actions.
3. Update the META-CODE Ω workflow to use the same dependency declaration and current action versions.
4. Add Pages artifact preflight checks for the ONECLICK root page and CEUNIA Studio entrypoints.
5. Update Pages deployment actions to current releases with Node.js 24 support.
6. Preserve the newer main-branch work, including recursive meta-observation v0.1, its tests/documentation, and the pinned META-CODE Colab notebook. This branch does not duplicate or overwrite those files.

## Previous verification evidence

The first version of this recovery pull request completed seven checks successfully, including the core test workflow and focused META-CODE workflow. The core workflow log reported **423 Python unit tests passed**, alongside JavaScript syntax checks, synthetic demonstrations, and Omega10 report generation. The META-CODE workflow verified its report and six-event CER chain.

That successful run predates the cleanup and the newer main-branch additions. It is historical evidence, not validation of this current branch head.

## Verification required for this revision

- Confirm all pull-request checks pass on the latest head.
- Confirm recursive meta-observation tests remain included and pass in the full core suite.
- Confirm META-CODE Ω report/CER checks pass with shared dependencies.
- Confirm Pages assembly preflight passes. The Pages deployment workflow must not be dispatched from this PR because it deploys externally.
- After merge approval, run the Pages deployment from `main`, then verify ONECLICK and Studio over HTTP and in desktop/mobile browsers, including asset paths, navigation, service-worker scope and offline behavior.

## Safeguards and product boundaries

- This branch is based on the latest main revision at creation; it preserves its newer commits.
- No merge to `main` has been performed.
- No Pages deployment has been triggered.
- No payment, merchant, external provider, or autonomous-agent execution has been activated.
- CEUNIA Studio currently uses browser-local storage; this does not provide server persistence, authentication, or cross-device synchronization.
- A local SHA-256 chain detects content alteration but does not independently prove identity, authorship, truth, or trusted time.
- ONECLICK remains a demonstration until its provider, payment, operational and human-confirmation boundaries are implemented and separately validated.
