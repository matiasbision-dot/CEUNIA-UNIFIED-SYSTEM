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

## Status
Implemented as an isolated recommendation component with unit tests. It is not yet wired into a production runtime or autonomous execution loop. CI is the next verification gate.
