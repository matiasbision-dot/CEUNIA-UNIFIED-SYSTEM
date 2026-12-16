# CEUNIA Ω MULTI-SINGULAR v1.0 — Reproduction report

**Run date:** 2026-12-16  
**Source archive:** Library artifact `ceunia_multi_singular_v1.py`, registered 2026-11-25  
**Scope:** synthetic protocol simulation  
**Execution:** original archived source, Python standard library  
**Default seeds:** 32  
**Internal tests:** 6/6 PASS  
**Source SHA-256:** `72c9fceb7c6ccd8a38fd130d77ba6a2d6eea204106d87a8595814dc9f0481e69`  
**Result payload SHA-256:** `fb2f46c0ed8dc8ab0d253349d0499f3bf24e99a207da915be99618068196d515`

## 1. Results

| Metric | Mean |
|---|---:|
| Isolated singulars, mean accuracy | 0.813789 (81.38%) |
| Best individual singular | 0.860313 (86.03%) |
| Shared-memory singulars | 0.966641 (96.66%) |
| Central pooled-memory reference | 0.966641 (96.66%) |
| Random-label placebo | 0.512031 (51.20%) |
| Secondary-domain task | 0.923125 (92.31%) |
| Shared minus isolated | +0.152852 (+15.29 percentage points) |
| Shared minus best individual | +0.106328 (+10.63 percentage points) |
| Shared minus central pooled | 0.000000 |

Shared-memory performance exceeded isolated mean in **32/32 seeds**. The bootstrap 95% interval for the mean shared-minus-isolated difference was [0.144668, 0.160195]. For shared-minus-central, the mean, standard deviation and interval were all exactly zero.

## 2. Main interpretation

The experiment shows that exchanging the partitioned evidence allows each distributed Singular to reach the same result as the centralized reference with access to the complete training set. It does **not** show a performance advantage over centralized pooling.

This is a valuable baseline, not evidence of emergent collective intelligence. The four perspective labels (`estructura`, `casos_limite`, `relaciones`, `variabilidad`) do not currently alter the prediction algorithm. Once all evidence is shared, every Singular effectively has the same pooled dataset and the same KNN rule.

## 3. Next experiment: MULTI-SINGULAR v2

To test whether plural perspectives add value beyond simply pooling more examples, v2 should:

1. Give each Singular a distinct, operationally implemented perspective or representation, not only a label.
2. Keep total information and data budgets matched across distributed and centralized controls.
3. Compare: isolated agents; pooled central model; distributed exchange; perspective-specialized agents; and an ensemble with explicit disagreement handling.
4. Test complementary, redundant, noisy and contradictory evidence.
5. Include communication cost, latency, memory cost, privacy exposure and robustness metrics.
6. Use held-out tasks/domains and preregistered hypotheses.
7. Preserve provenance and report negative as well as positive outcomes.

A genuine collective contribution requires a reproducible improvement over a fair centralized baseline, or another clearly specified benefit such as robustness, interpretability, resilience or privacy under matched resource constraints.

## 4. Limits

- Synthetic data generated from a known rule.
- Simple KNN classifier.
- No human participants or brain data.
- No demonstration of consciousness, subjectivity, general intelligence or real-world social behavior.
- The secondary-domain task is a separate synthetic task, not a real-world transfer validation.
- This run reproduces the original archived source. The normalized repository copy should be checked against the archived source hash before it is treated as byte-identical.

## 5. Decision

**Status:** `REPRODUCED_BASELINE_WITH_LIMITS`  
**Punto Albedrío recommendation:** preserve v1.0 as the baseline; do not claim emergent superiority; prioritize v2 with matched central controls and operational perspective specialization.

---
CEUNIA SINGULARS Ω | MULTI-SINGULAR | Evidence before claims
