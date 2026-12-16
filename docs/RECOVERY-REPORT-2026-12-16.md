# CEUNIA CI recovery and Pages preflight report

**Date:** 2026-12-16  
**Repository:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Base:** current `main` including recursive meta-observation v0.1 and META-CODE Colab notebook  
**Work branch:** `fix/ci-dependency-recovery-v2`  
**Status:** all pull-request validation checks passed; deployment remains gated and unexecuted.

## Context and root cause

The earlier core workflow failed because `tests/test_ceunia_meta_code_omega.py` imports `ceunia_meta_code_omega.py`, which imports NumPy, while the core workflow did not declare/install that dependency. The original failure run was `49870449130`.

Since then, `main` independently received a direct `pip install numpy` correction. This recovery branch is based on that newer main revision and replaces the one-off install with a shared bounded dependency file so core and focused META-CODE workflows use the same dependency contract.

## Changes in this recovery branch

1. Add `requirements-ci.txt` with `numpy>=1.24,<3`.
2. Update core and META-CODE workflows to install shared requirements and run `pip check`; remove the nonexistent `commercial` compile path.
3. Add Pages artifact preflight checks for the ONECLICK root page and CEUNIA Studio entrypoints.
4. Split Pages validation from deployment: pull requests assemble and upload the Pages artifact for verification, while the deployment job is explicitly skipped on pull requests and runs only for main-branch pushes or manual dispatch.
5. Modernize all 12 repository GitHub Actions workflows to current major releases compatible with Node.js 24.
6. Preserve the newer main-branch work, including recursive meta-observation v0.1, its tests/documentation, and the pinned META-CODE Colab notebook. This branch does not duplicate or overwrite those files.

## Final verification evidence

On the latest code revision before this report-only update, all **12 validation checks passed**:

- Core workflow: **431 Python unit tests passed**, including recursive meta-observation tests.
- META-CODE Ω: 2 focused unit tests passed; **6/6 smoke validations passed**; report and six-event CER chain valid.
- Quality gates, connector contracts, agent framework, provider contracts, INTER-IA, transport conformance, identity audit, PostHog and meta-intelligence unit tests: all passed.
- Pages `validate-site` job successfully assembled the multi-app artifact and verified all four entrypoints.
- Pages `deploy` job was **skipped** on the pull-request event, as designed.
- JavaScript syntax, Python compilation, CEUNIA/ONECLICK synthetic rehearsals and Omega10 benchmark: passed.
- Two synthetic JSON reports were uploaded as workflow artifacts.
- All 12 successful job logs were reviewed: no Node.js 20 action-runtime deprecation warnings and no `punycode` deprecation warnings.

The report update itself does not change application code or workflow definitions. The final PR head should still be checked after this documentation-only commit.

## Remaining release gate

- Merge only after the final PR head has successful checks and explicit approval.
- Deploy Pages only from `main` or a deliberate manual dispatch after merge approval.
- After deployment, verify ONECLICK and Studio over HTTP and in desktop/mobile browsers, including asset paths, navigation, service-worker scope and offline behavior.

## Safeguards and product boundaries

- This branch is based on the latest main revision at creation; it preserves its newer commits.
- No merge to `main` has been performed.
- No Pages deployment has been triggered.
- No payment, merchant, external provider, or autonomous-agent execution has been activated.
- CEUNIA Studio currently uses browser-local storage; this does not provide server persistence, authentication, or cross-device synchronization.
- A local SHA-256 chain detects content alteration but does not independently prove identity, authorship, truth, or trusted time.
- ONECLICK remains a demonstration until its provider, payment, operational and human-confirmation boundaries are implemented and separately validated.


## Actualización posterior al merge y despliegue — 16-12-2026

Este informe conserva el estado de la etapa de pull request descrita arriba. **La frase “deployment remains gated and unexecuted” corresponde al momento de esa revisión y no representa el estado final posterior.**

Actualización verificada:
- PR #165 fue fusionado en `main`.
- Commit resultante: `1fee0deb4a6ea52a33a1729371d22983c293e207`.
- Workflow de publicación: [run 49879796431](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/actions/runs/49879796431).
- Jobs `validate-site` y `deploy`: ambos `success`.

La publicación queda confirmada por GitHub Actions. La apertura desde navegadores y redes independientes, la experiencia móvil/desktop, el service worker y el comportamiento offline siguen requiriendo prueba externa. Ver `docs/CEUNIA_PUBLIC_RELEASE_AUDIT_2026-12-16.md`.

La oferta comercial inicial de CEUNIA Studio se limita a un piloto asistido, local y de un solo operador/dispositivo. No declara un SaaS multiusuario ni integraciones productivas. Ver `docs/CEUNIA_STUDIO_PILOT_OFFER_V1.md`.
