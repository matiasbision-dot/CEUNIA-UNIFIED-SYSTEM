# CEUNIA Intent Engine v2

**Status:** implementation proposal in PR; rule-based arbitration layer, not a universal natural-language understanding claim.

## Why v2

The existing `core/intent.py` is a narrow ONECLICK Spanish order-slot extractor. It remains useful for product, quantity and fulfillment extraction. Intent Engine v2 adds a provider-neutral arbitration contract for multiple intent hypotheses from language models, speech parsers, UI events or domain adapters.

## Resolution model

- Preserve candidate goal, desired outcome, constraints, preferences and affected parties.
- Require explicit evidence and configurable confidence thresholds.
- Compare the leading candidate against the runner-up.
- Ask a clarification question when hypotheses are too close.
- Abstain when evidence or confidence is insufficient.
- Keep intent recognition separate from permission and action authorization.
- Mark external, irreversible or reserved outcomes as requiring authorization.
- Produce a timestamped SHA-256 decision record.

## Integration direction

Upstream models may generate hypotheses; this module arbitrates them deterministically. MEIC Ω can consume the resulting intent decision as context for Punto Albedrío. Domain-specific extractors such as ONECLICK remain specialized adapters rather than being replaced.

## Limits and validation

Confidence is supplied by upstream components and is not automatically calibrated. This layer does not prove intent understanding. Before production use, benchmark multilingual, ambiguous, negated, conflicting, multi-intent, speech-transcribed and adversarial inputs; measure calibration, abstention quality, clarification rate and downstream task success. Never infer consent or authorization from inferred intent.
