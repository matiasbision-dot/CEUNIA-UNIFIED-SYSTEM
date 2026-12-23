# SOMNIA Ω 0.1 — safety, privacy and governance

## Safety boundary

SOMNIA 0.1 is a wellness / environmental prototype. It is not a diagnostic, therapeutic or life-support system. It must not claim to treat insomnia, apnea, cardiovascular disease, neurological conditions, tissue injury or biological aging.

## Human control

- User can disable all sensing and all outputs independently.
- Immediate physical / accessible stop control for any actuator.
- No restraint, enclosure lock, automated repositioning or forced wake/sleep control.
- No automated medication, supplement, nutrient, infusion or injection delivery.
- No neural stimulation or gene / cell intervention.
- Do not use audio, vibration or light patterns as medical treatment without appropriate evidence and regulatory review.

## Privacy

- Prefer local processing.
- Store sound-level measurements, not speech or room audio recordings.
- No camera or microphone capture of the sleeper by default.
- Explicit, granular consent for each device and data category.
- No raw biometric upload to cloud or public repository.
- Exports must be user initiated and must exclude identifiers unless required.
- Separate identity data from physiological event records where feasible.

## Failure behavior

- Sensor disconnect / low signal quality: mark data unavailable and abstain.
- Conflicting sensors: preserve each source separately; do not silently average.
- Control failure: stop retries and restore safe default environment.
- User stop: terminate active output immediately.
- Suspected acute medical issue: do not diagnose; display a neutral instruction to seek appropriate medical help. The prototype is not an emergency monitor.

## Regulatory and clinical boundary

Any later feature intended to diagnose, prevent, monitor or treat a medical condition requires a separate intended-use assessment, clinical evidence, risk management, quality controls and applicable regulatory review before deployment. Nutrient / medication delivery and biological interventions are out of scope for this prototype.

## Prohibited claims

- “Three hours equals eight hours.”
- “Complete body scan.”
- “Detects all deficiencies.”
- “Rejuvenates cells” or “reverses aging.”
- “Repairs tissues during sleep.”
- “Optimizes hormones” without a validated clinical method and indication.
