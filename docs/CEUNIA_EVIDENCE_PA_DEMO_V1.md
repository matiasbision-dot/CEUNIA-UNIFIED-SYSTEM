# CEUNIA Evidence + Punto Albedrío: end-to-end demo v1.1

**Status:** deterministic software demonstration using synthetic fixtures. It is not a scientific benchmark or a production evidence service.

## Flow

1. Three paired cases: favorable synthetic signal, neutral/no demonstrated gain, and explicit negative evidence.
2. The Learning Continuum evaluates each pair without automatic promotion.
3. Punto Albedrío records `WAIT` for each case.
4. NEOGÉNESIS appends six events: three evaluations and three PA checkpoints.
5. The event ledger is exported as JSONL and verified independently from the in-memory runtime.
6. A manifest records fixture, report, report-file, JSONL and final-event hashes.

## Guardrails

- Synthetic evidence remains synthetic; no external transfer is claimed.
- Negative evidence is preserved.
- No action-result event is emitted and no execution is authorized.
- Tampering with an exported event causes independent verification to fail.
- The workflow runs locally in GitHub Actions and uploads an inspectable artifact package named `ceunia-evidence-pa-demo`.
- Artifact retention is 30 days per workflow run; historical artifact IDs may expire.

## Reproduction

Run:

```bash
python -m unittest tests.test_evidence_pa_end_to_end_demo -v
python -m examples.ceunia_evidence_pa_demo
```

The workflow also checks the persisted report and ledger bytes against the manifest. This verifies software integrity for the fixture, not scientific efficacy, independent external provenance, consciousness, or autonomous agency.

## Historical provenance

The original stacked draft recorded a successful dedicated run `49241412194` and artifact ID `16729097256`. Those are historical references; current availability depends on GitHub's artifact-retention window.
