# GitHub Optimization Ω — 22 December 2026

**Repository:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Branch policy:** `main` remains the canonical integration line. No mass merge, force-push, branch deletion, or automatic closure is authorized by this plan.

## 1. Verified snapshot

Snapshot taken from GitHub repository APIs on 2026-12-22 (UTC). Counts are point-in-time and should be refreshed before any destructive operation.

| Indicator | Observed |
|---|---:|
| Open pull requests | 53 |
| Open PRs in draft | 44 |
| Open PRs ready for review | 9 |
| Open PRs not targeting `main` | 9 |
| Open PRs not updated for at least 7 days | 33 |
| Open PRs not updated for at least 14 days | 11 |
| Non-PR open issues returned in the first issue page | 12 |
| Workflow runs recorded by GitHub at snapshot | 4,456 |

The PR inventory is not a quality score. Drafts may contain valuable experiments, dependencies, or historical evidence. Age alone is not a reason to close or delete.

## 2. Current verified completion

- PR #300 ETHERIA TRUST Ω v1 was merged to `main` after all 8/8 `pull_request` workflows completed successfully. Merge commit: `508a014affb0f276df22f9f362dcc5a770fd37c8`.
- PR #301 GitHub optimization documentation was merged after all 7/7 `pull_request` workflows completed successfully. Merge commit: `0d514ab260dd51d35265ae543d8fb2d9ac28a2d0`.
- PR #294 Ω3.3 cost/risk/inertia guardrails was merged after all 9/9 `pull_request` workflows completed successfully. Merge commit: `8425731c21ef403db087647ea30196378f7199f7`.
- The implementation is local and fail-closed. It does not register an EAS schema, perform production signatures, call RPC, issue attestations, mint NFTs, or broadcast transactions.
- This plan refreshes the integration manifest to pin the merged commit and changes the Etheria Trust branch reference to `main`.

## 3. Priority triage

### P0 — preserve canonical state and unblock core runtime

| PR | Workstream | Required action before merge |
|---|---|---|
| #297 | Runtime + Living Memory + PA + CER | Rebase onto current `main`; inspect the 46-commit/18-file diff; validate durable-memory behavior, approval scope, anti-replay, hard provider limits and SQLite security; require fresh full CI. Do not infer production readiness from mocks. |
| #266 | Living Memory/CER/PA integration bridge | Rebase only after #297 dependency decision; compare its 3-file bridge contract with the merged runtime; retain only non-duplicated adapters and tests. |
| #294 | Ω3.3 cost/risk/inertia guardrails | **Merged** after 9/9 workflows succeeded. The 2,000-seed/family benchmark remains a separately recorded post-merge experiment, not a claimed result. |

### P1 — scientific and platform capabilities

| PR | Workstream | Required action |
|---|---|---|
| #264 | TIFT / MetaTiempo | Execute notebook in clean CI/Colab; verify imports, dependencies, seed and artifact reproducibility; preserve negative T7-O8 results. |
| #263 | BIOCHRON offline twin | Run tests; inspect concurrency/idempotency; validate offline reconciliation and privacy limits. |
| #262 | Recursive Living Memory learning | Resolve dependency on the temporal-cycle PR it references; verify out-of-sample evaluation, rollback, consent and durable persistence before promotion. |
| #250 | VES v1.0 | Treat as a proposed standard, not an approved certification; reconcile its base, run current CI and review metric definitions/fixtures. |
| #274 | DOT Territorial MVP | Complete HTTPS/mobile, permission denial/grant, Overpass failure, export and local-delete manual tests before public release. |

### P2 — documentation, strategy and historical experiments

- Reconcile documentation-only PRs with current `main` before merging; prefer one canonical document and update indexes once.
- Keep historical experiments and negative results in the learning cluster; do not promote them to runtime merely to reduce the open-PR count.
- For old PRs #1–#8 and the long-lived drafts, make an explicit RESCUE, REBASE, SUPERSEDE or CLOSE decision with evidence and owner review.
- PRs targeting non-`main` branches (#77, #58, #55, #53, #29, #28, #27, #23, #21) form dependency chains. Review topologically; do not retarget them all to `main`.

## 4. Merge and branch policy

1. One PR = one bounded concern; avoid giant multi-module PRs.
2. Before merge: current base, non-conflicting diff, tests, security/privacy review, documentation/index update and human approval.
3. Merge order follows explicit dependencies. Never merge a child branch before its parent contract is present.
4. Use squash for self-contained feature PRs; preserve commit history for research experiments when that history is evidence.
5. A merged PR branch is eligible for deletion only after verifying the merge SHA, no unique commits, no downstream branch dependency and no user-requested preservation.
6. Never delete unassociated branches solely because they are old. Compare commits and tree contents first.
7. Keep `main` protected by required CI and human review where repository permissions/settings allow. This snapshot did not establish that branch protection is enabled; verify settings in GitHub before relying on it.

## 5. CI efficiency without reducing assurance

- Keep fast syntax, lint, unit and contract checks on every PR.
- Keep expensive synthetic benchmarks separate from the fast core suite; publish seed, config, artifact and run URL.
- Run full integration tests on merge candidates and scheduled/nightly runs; do not replace required correctness checks with a green status from a different SHA.
- Add workflow concurrency cancellation for superseded runs only when the workflow is safe to cancel.
- Cache dependencies with lockfile-keyed caches; pin action versions and Python versions.
- Use path filters only for genuinely independent workflows. Shared core, contracts, schemas and integration manifest changes must trigger relevant cross-cutting checks.
- Avoid duplicate workflows that test the same suite with different names unless they protect distinct contracts.
- Every CI result must be tied to the exact head SHA. A prior successful SHA does not validate a later documentation or code commit.

## 6. Repository navigation and release hygiene

- Keep `README.md` as the public entry point and `docs/INDEX.md` as the canonical document map.
- Every major module should have: contract, implementation, tests, evidence/status, known limitations and owner/next action.
- Use stable labels consistently: `priority:P0/P1/P2`, `type:feature/docs/research/security`, `status:blocked/ready/needs-evidence`. Create labels before bulk application.
- Keep issues for outcomes and cross-PR work; use PRs for code changes. Link every PR to its issue and every issue to its evidence.
- Publish releases only from reviewed `main` commits with a changelog and verified artifacts.

## 7. Branch ruleset audit

The active repository ruleset `C22` targets the default branch and currently includes deletion and non-fast-forward restrictions, Copilot code review, code-quality scanning, and a required-status-check rule with an **empty required-check list**. Therefore, CI may run and report success without being enforced as a merge prerequisite by this ruleset. The legacy branch-protection endpoint could not be inspected with the connected integration permissions; the branch metadata reported `protected=true` but legacy protection `enabled=false`.

**Action required in GitHub settings:** configure explicit required status checks for the canonical CI workflows (core tests, integration quality gates, connector contracts, INTER-IA adapter, MCP Ω2, PostHog adapter, Metaintelligence Unification and synthetic benchmarks where appropriate). Prefer fast correctness checks as required checks and keep expensive benchmark jobs as a separate, documented gate when their runtime makes them unsuitable for every PR. Confirm the exact check-run names from a fresh PR before selecting them. Do not assume Copilot review is equivalent to a human approval policy.

The available GitHub integration did not expose ruleset mutation or legacy branch-protection write permissions, so this report records the required change but does not claim to have applied it.

## 8. Immediate execution queue

1. Refresh current PR metadata and exact-head workflow results.
2. Keep #297 in draft until approval authentication, durable anti-replay, provider-side hard limits and SQLite deployment controls are implemented and reviewed.
3. Resolve the #297 → #266 dependency and duplication; #266 is 36 commits behind `main`.
4. Reproduce #264 and validate #263/#262 after controlled integration with current `main`.
5. Consolidate remaining documentation PRs and update the canonical index.
6. Configure required status checks manually in GitHub settings; C22 still has an empty required-check list.
7. Produce a deletion candidate list only after commit ancestry and downstream references are checked.

## 9. Explicitly not done

This document is a verified inventory and execution policy, not evidence that every open draft has been completed. PRs #300, #301 and #294 were merged in this optimization pass. No branches were deleted, no issues were bulk-closed, no on-chain operations were performed, and no production deployment was made.

## 10. Post-merge refresh — 22 December 2026

After merging #301 and #294, branch comparisons were recalculated against the current `main` head. These counts supersede the earlier triage figures for the listed branches:

| PR | Branch commits ahead of `main` | Commits behind `main` | Current disposition |
|---|---:|---:|---|
| #297 | 46 | 4 | Draft; 9/9 exact-head workflows successful; security hardening still blocks provider staging. |
| #266 | 6 | 36 | Draft; defer until #297 dependency and duplication are resolved. |
| #264 | 8 | 54 | Ready; stale base, controlled rebase/replay and reproducibility review required. |
| #263 | 4 | 54 | Ready; stale base, offline reconciliation and privacy review required. |
| #262 | 11 | 55 | Ready; stale base and dependency review required. |
| #250 | 43 | 92 | Ready; major base divergence, treat as a standard proposal rather than approved certification. |
| #274 | 9 | 29 | Draft; manual HTTPS/mobile/permissions/export/delete tests remain outstanding. |

PR #297 exact head `21af550d83d516c563c84e15e8bc0e742f7e5afd` completed all 9/9 `pull_request` workflows successfully. Its code remains a local reference implementation: approval objects are not authenticated credentials, anti-replay state is process-local, and provider overrun detection occurs after invocation. Do not enable real provider calls until those controls are replaced with authenticated, durable, atomic and provider-enforced mechanisms.

The connected GitHub tools do not expose a safe rebase/cherry-pick operation. No branch was rewritten or force-pushed in this pass. Mergeability and ahead/behind counts must be refreshed again before each subsequent merge.
