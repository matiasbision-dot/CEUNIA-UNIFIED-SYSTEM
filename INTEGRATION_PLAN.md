# CEUNIA repository inventory and integration plan

## Purpose
This Colab notebook is an **inventory and source-packaging utility**, not a functional merge of repositories and not a deployable CEUNIA runtime.

## Scope
- Clone the five named public CEUNIA repositories into an isolated Colab workspace.
- Inventory files and calculate SHA-256 hashes.
- Parse Python syntax and notebook JSON without executing imported source or notebooks.
- Produce a manifest and static-review signals for manual inspection.
- Package each repository under its own namespace to avoid filename collisions.

## Safety
- The notebook uses a fixed workspace under `/content/CEUNIA_WORKSPACE`.
- If a source destination exists but is not a Git repository, the notebook stops instead of deleting it.
- Git clone has a bounded timeout.
- It does not load secrets, authenticate to external services, or run repository code.
- Generated output may be replaced only inside the notebook's own workspace.

## Functional integration is separate
The historical `ceunia_omega` engine is intentionally excluded from this inventory release because it duplicates the more mature canonical runtime, memory, and Punto Albedrío implementations in `main`. Do not run two competing orchestration cores.

## Next steps after inventory
1. Review duplicate paths and source provenance.
2. Compare implementations and tests before selecting canonical modules.
3. Integrate through explicit contracts and a single runtime.
4. Run regression and security tests.
5. Record each promotion with commit, tests, limitations, and rollback path.

## Evidence limits
A file inventory, syntax parse, or SHA-256 manifest does not establish code correctness, source authenticity, runtime compatibility, or production readiness.
