# CEUNIA SOMNIA Ω — viable scope 0.1

**Status:** design specification; no device integration or clinical validation is claimed.

SOMNIA Ω is the sleep-and-recovery subsystem of CEUNIA META-BODY Ω. The first implementation is a **non-invasive, advisory, local-first sleep environment**, not a medical device and not a system that replaces sleep duration.

## Objective

Observe sleep-related signals and environmental conditions, recommend or apply only user-authorized reversible environmental adjustments, and evaluate outcomes over time.

## Included in 0.1

- Bedside / under-mattress pressure or movement sensor adapter, if supported by the selected hardware.
- Contactless respiration / movement sensor adapter, if validated for the intended use.
- Room temperature, humidity, light and sound-level sensors.
- Optional user-owned wearable imports with explicit permission.
- Sound playback and ambient lighting control, with user-defined schedules and hard limits.
- Optional low-intensity mechanical vibration only as a separately enabled comfort feature, never as a claim of tissue repair or sleep-stage treatment.
- Local event ledger, consent registry, data-quality checks, Punto Albedrío and recovery dashboard.
- CSV / JSON export with provenance metadata.

## Explicitly excluded from 0.1

- Claiming that 3 hours of sleep equals 8 hours.
- Diagnosing sleep disorders or replacing polysomnography.
- Inferring vitamin, mineral, hormone, medication or nutrient deficiencies from mattress / radar signals.
- Automatic dispensing, injection, infusion, medication dosing or supplement administration.
- CRISPR, Yamanaka factors, stem-cell products, senolytics, gene therapy or other biological interventions in the bed.
- Brain stimulation, transcranial stimulation or closed-loop neural stimulation.
- Automated body repositioning or any actuator that can restrain, injure or wake the user unexpectedly.
- Cloud transfer of raw biometric data by default.

## System boundary

SOMNIA is an environmental and observational subsystem under META-BODY. It may import clinician-provided measurements and user-authorized device data, but it does not convert them into diagnoses or treatment orders.

## Operating principle

Observe → assess data quality → propose → obtain consent / apply pre-authorized safe bounds → measure → preserve / adjust / stop → review.

If signal quality is poor, a sensor is unavailable, or measurements conflict, the system abstains from physiological inference and falls back to the user's default sleep environment.

## First deliverable

A software-only simulator using synthetic data, followed by a passive sensing pilot on existing hardware. Do not build a custom bed or connect actuators until the simulator, privacy controls, and failure-state tests pass.

See: TECHNICAL-SPEC.md, SAFETY.md, EXPERIMENTS.md and schemas/somnia-event.schema.json.
