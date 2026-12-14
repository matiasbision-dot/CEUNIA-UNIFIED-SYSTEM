# CEUNIA CI Artifact Import v1

## Purpose

Import validated CI benchmark reports into the append-only NEOGÉNESIS evidence log. The importer is an experimental research/governance bridge. It does not fetch artifacts itself, execute actions, modify models, authorize deployment, or promote synthetic results.

## Inputs

The caller supplies decoded report dictionaries from:
- PACR v0.4 synthetic nonstationary classification report.
- Potercia v2 report and its independent seeds 32–63 replication.
- Learning Ω EXP-001 synthetic meta-learning report.
- NEOGÉNESIS + Punto Albedrío deterministic replay report.

The domain adapters validate each report's canonical digest and protocol-specific invariants before normalization. Potercia reports can be pooled only when protocol signatures match and seed sets are disjoint/contiguous. Learning Ω TEST and TRANSFER remain separate families.

## Event model

1. One `observation` event per normalized EvidenceRecord, retaining metric, unit, domain, task family, protocol, cohort, sample size, source report hash, artifact references and limitations.
2. Comparisons are formed only when domain, task family, protocol, comparison group, metric, unit, direction and scope all match.
3. Baseline/candidate pairs produce an `evaluation` event. Inferential intervals and multiple-testing corrections are not recomputed; source reports remain authoritative for those.
4. Each synthetic comparison receives a consultative Punto Albedrío `wait` checkpoint. It does not execute an action or authorize promotion.
5. The NEOGÉNESIS replay report is imported as a separate integrity observation. Its hash-chain/replay success is not evidence of human benefit, real-world efficacy, consciousness or autonomous agency.

## Operational entry point

`scripts/import_learning_continuum_artifacts.py` consumes the five decoded JSON reports, validates them through the domain adapters, creates a new JSONL event log and a JSON manifest, and verifies the event chain before writing. It refuses to overwrite existing output files.

The manual GitHub Actions workflow `.github/workflows/ceunia-learning-continuum-import.yml` downloads the retained source artifacts by their exact workflow run IDs, runs the importer, and uploads `ceunia-learning-continuum-neogenesis-import`. It is `workflow_dispatch` only. No automatic import occurs on every push or benchmark run.

## Integrity and replay

- Deterministic event IDs are derived from the import prefix and source record identity.
- Exact re-imports within an existing runtime are idempotently skipped.
- Reusing an event ID with different content is rejected as a collision.
- Runtime SHA-256 chain verification remains available through `NeogenesisRuntime.verify_chain()`.
- Source artifact IDs/URLs and report SHA-256 values are retained independently.

## Current boundaries

All imported benchmark families are synthetic. PACR log-loss, Potercia MAE/MSE, and meta-learning TEST/TRANSFER losses are not combined into a universal score. Synthetic gains are research observations only. No production integration, autonomous self-modification, deployment, action execution, or main-branch change is authorized by this module.
