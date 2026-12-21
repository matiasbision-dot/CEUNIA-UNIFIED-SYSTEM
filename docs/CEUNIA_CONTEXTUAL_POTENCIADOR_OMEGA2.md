# CEUNIA Contextual Potenciador Ω2

## Purpose
Add a conservative selection layer between the CEUNIA core and optional Potercia/Metapotercia strategies. It evaluates whether a candidate merits recommendation in the current context. More adaptation, memory, transfer, or meta-observation is not assumed to be better.

## Evidence motivating the change
The recovered Poterciador Integrado v2 report is exploratory synthetic evidence. On its main task, C2 Adaptativo and C3 Poterciador have identical mean log-loss (0.5320637). On the held-out synthetic task, C2 Adaptativo (0.5646751) is slightly better than C7 Integrado (0.5659467). These results motivate guarded selection rather than unconditional stacking. They do not establish real-world performance or statistical significance.

The separate MetaPotercia pilot also showed context-dependent effects. Therefore the baseline remains a valid option and negative results remain in the learning record.

## Decision policy
A candidate is recommended only when: (1) its evidence belongs to the exact requested context; (2) the sample floor is met (default 100 comparable OOS observations); (3) relative OOS loss improvement meets the configured minimum (default 1%); (4) incremental cost, risk, and inertia remain within configured limits. If no candidate passes, retain baseline. If no candidate evidence exists for the context, return wait_for_evidence.

## Governance
Recommendation is not authorization. Selection is not execution. The selector does not mutate model weights or allocate resources. Losses must be measured on comparable out-of-sample observations. Contexts must be defined before evaluation. Thresholds are provisional policy defaults, not universal constants. Paired uncertainty intervals and multi-seed robustness are required before production promotion.

## Implementation and verification status
- Isolated recommendation component implemented in `ceunia/contextual_potentiator.py`.
- Six unit tests added in `tests/test_contextual_potentiator.py`.
- All eight pull-request CI workflows completed successfully.
- PR #286 merged into `main` as squash commit `6bdedbb6f98ae5ed27aef39258be78a5dfd8e101`.
- Code, tests, and this document were fetched again from `main` after merge.

## Runtime integration Ω2.1
The selector is connected to the existing `NeogenesisRuntime` through `recommend_potentiation`. The method accepts typed, caller-supplied candidate evidence, evaluates the requested context, maps the recommendation to a Punto Albedrío checkpoint, and appends it to the existing hash-chained ledger. It does not create a parallel runtime.

- `POTENTIATE` maps to a PA `transform` recommendation.
- `KEEP_BASELINE` maps to `continue`.
- `WAIT_FOR_EVIDENCE` maps to `wait`.
- The checkpoint records the selector rationale, evidence references, and initiator attribution.
- Authorization remains `not_granted`; execution remains `not_executed`.
- Integration tests cover eligible recommendations, missing context evidence, guardrail rejection, typed input validation, and ledger integrity.

## Maturity boundary
The selector and its NEOGÉNESIS recommendation bridge are implemented as local code and covered by automated tests. They remain advisory: no candidate is applied, no model weights are changed, no resources are allocated, and no external action is executed. CI success verifies repository checks, not real-world efficacy. Thresholds remain provisional. Production promotion requires paired uncertainty intervals, multi-seed robustness, representative real-world evaluation, and explicit integration review.
