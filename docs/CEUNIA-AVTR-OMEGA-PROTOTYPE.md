# CEUNIA AVTR Ω — Prototype v0.1

**Status:** experimental software prototype; advisory-only; no vehicle integration.

## Purpose
Explore a CEUNIA mobility decision-support layer inspired by human-machine-nature interaction goals represented by the Mercedes-Benz VISION AVTR concept. This is not a Mercedes-Benz product, partnership, endorsement, vehicle interface, or compatibility claim.

## Architecture
1. Input adapter (future): documented, permissioned route alternatives. Current prototype accepts explicit Python objects.
2. Context evaluator: validates ETA, energy estimate, risk, confidence, and accessibility.
3. Punto Albedrío gate: returns CONTINUE, REVIEW, WAIT, or STOP.
4. Human confirmation: required before any real-world choice.
5. Evidence ledger (future): source, timestamp, units, model version, input digest, recommendation, confirmation, and observed outcome.

## Current algorithm
Eligible alternatives must be accessible and satisfy risk_score <= 0.35.
Transparent cost score: 45% normalized ETA + 25% normalized energy + 30% risk.
Low confidence (< 0.60) or a top-two score gap <= 0.08 triggers REVIEW. If no option passes hard constraints, output STOP. Empty input returns WAIT. These are initial engineering defaults, not validated safety thresholds or empirically optimized weights.

## Output contract
Evaluation contains selected route ID (or null), PA action, per-route scores, reasons, and explicit requires_human_confirmation=true and advisory_only=true flags.

## Safety boundary
- No CAN bus, OBD, steering, braking, throttle, battery-management, or ADAS connection is implemented.
- No command can be sent to a vehicle by this module.
- It does not replace driver judgment, certified vehicle systems, traffic law, or manufacturer procedures.
- Real deployment requires manufacturer-approved interfaces, hazard analysis, cybersecurity review, privacy assessment, validation, and applicable certification.
- Biometric data is out of scope for v0.1. Any later use requires explicit, revocable consent and data minimization.

## Validation plan
Run deterministic unit tests first. Then add seeded synthetic scenarios, sensitivity analysis, paired baselines, uncertainty calibration, and independent review. Synthetic results must never be described as road, driver, vehicle, or production evidence.

## Next increments
- v0.2: provenance-aware input schema with units, timestamps, source quality, and stale-data rejection.
- v0.3: scenario simulator and reproducible benchmark.
- v0.4: privacy-preserving preference memory with explicit consent.
- v0.5: ONECLICK service handoff as a separate permissioned adapter.
- Later: assess official manufacturer interoperability; assume no access or compatibility.
