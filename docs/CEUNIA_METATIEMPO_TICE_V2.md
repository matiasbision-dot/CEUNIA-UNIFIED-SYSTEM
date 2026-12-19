# CEUNIA MetaTiempo Ω / TICE v2: scalable temporal primitives

**Status:** proposed scalable local reference implementation; not a production clock or prediction system.  
**Scope:** deterministic sequence generation, safe sequence pairing, sourced equinox anchors, and aggregate observable interaction windows.

## What is optimized

1. **Variable horizon:** sequence generators accept configurable seeds and lengths instead of hard-coding seven values.
2. **No silent truncation:** paired sequences must have equal lengths; mismatches raise an explicit error.
3. **Input hardening:** rejects booleans masquerading as integers, negative counts, NaN/infinite durations, and invalid uncertainty values.
4. **Astronomical traceability:** equinox anchors retain source, timezone-aware timestamp, and uncertainty; duplicate event IDs are rejected; UTC normalization and signed offsets are available.
5. **Scalable aggregation:** non-overlapping interaction windows can be aggregated without averaging averages or losing count totals.
6. **Backward compatibility:** canonical 7-pair sequences remain exactly 1,2,4,8,16,32,64 and 3,6,9,15,24,39,63.

## Canonical arithmetic

Binary doubling: `1, 2, 4, 8, 16, 32, 64`.

3/6-seeded Fibonacci-type recurrence: `3, 6, 9, 15, 24, 39, 63`.

The label “Fibonacci de Tesla” remains a CEUNIA research label and is not a historical attribution to Nikola Tesla. These recurrences and the 64−63=1 relation are arithmetic facts, not validated physical clocks or predictors.

## Equinox calibration contract

An anchor is valid only when it has:
- unique event ID;
- March or September equinox label;
- timezone-aware event timestamp;
- named source/ephemeris;
- finite, non-negative uncertainty in seconds.

This library validates and compares supplied anchors. It does not fetch or calculate ephemerides. Production calibration should ingest a declared authoritative ephemeris, preserve its version and retrieval timestamp, and compare predictions against independent observations.

Equinoxes are astronomical reference events. They do not imply equal daylight at every location, physical pole integration, portals, or cross-dimensional effects.

## Interaction window contract

Each window stores elapsed seconds, word count, observed state transitions, and explicitly recorded learning events. Aggregation sums raw totals across **non-overlapping** windows. It does not infer cognition or learning validity, and does not expose hidden model compute or subscription limits.

## Tests and maturity

Ten unit tests cover canonical compatibility, longer sequence generation, input rejection, safe pairing, UTC conversion, duplicate anchor detection, finite numeric validation, and aggregation.

Not yet implemented: ephemeris provider integration, circadian sensor integration, event persistence schema migration, prediction claims, or autonomous actions. Those should be separate adapters with provenance, uncertainty, consent, and Punto Albedrío review.
