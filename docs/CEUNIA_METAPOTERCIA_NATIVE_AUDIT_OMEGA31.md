# MetaPotercia native results audit Ω3.1

## Why this exists

The native `episode_results.csv` produced by `metapotercia_omega_v1.py` contains `family`, `seed`, `arm`, and `MAE`. It does not contain per-arm cost, risk, or inertia measurements. Ω3.1 therefore performs only the comparison the source file supports: paired MAE differences against `Core`, within each family and seed.

It deliberately does not manufacture missing fields or replay the contextual Potenciador selector.

## Run

```bash
python experiments/CEUNIA_METAPOTERCIA_NATIVE_AUDIT_OMEGA31.py episode_results.csv \
  --output metapotercia_native_audit_omega31.json \
  --bootstrap-iterations 10000
```

## Interpretation

For each family and arm, the audit calculates candidate MAE minus Core MAE on matched seeds. Negative values favor the candidate. It reports mean paired difference, bootstrap 95% interval over seed-level differences, and counts of improved/deteriorated seeds. Incomplete pairs are excluded, never imputed. Duplicate family/seed/arm rows and invalid MAE values are rejected.

The intervals are descriptive and do not adjust for multiple comparisons. Synthetic benchmark results do not establish real-world efficacy.

## Relationship to Ω3

- Ω3.1 native audit: evidence-compatible analysis of existing MetaPotercia episode CSVs.
- Ω3 paired evaluator: accepts richer per-seed OOS evidence including cost/risk/inertia and replays the contextual selector.
- These are complementary workflows. A native MAE audit is not evidence that the contextual selector's cost/risk/inertia gates were satisfied.
