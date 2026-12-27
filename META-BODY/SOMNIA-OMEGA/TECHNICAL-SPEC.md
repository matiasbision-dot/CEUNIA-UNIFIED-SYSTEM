# SOMNIA Ω 0.1 — technical specification

## 1. Architecture

1. **Sensor adapters:** receive measurements from supported devices; no device is assumed available until compatibility is verified.
2. **Normalizer:** maps readings to versioned events with units, timestamps, source, quality and consent scope.
3. **Sleep context estimator:** produces non-diagnostic estimates of movement, respiratory trend and sleep/wake context. Stage classification is optional and must be labelled as an estimate.
4. **Environment monitor:** reads room temperature, humidity, illuminance and sound level.
5. **Adaptive environment core:** recommends reversible changes to lighting, audio and room climate within user-defined bounds.
6. **Punto Albedrío gate:** checks permission, confidence, safety bounds and whether action is necessary.
7. **Metaobserver:** distinguishes observation, inference, recommendation and measured outcome.
8. **Local ledger and export:** append-only event records, integrity checks and user-controlled export.

## 2. Initial hardware profile

The prototype should use commercially available components rather than custom medical hardware:
- Existing Android phone or local hub.
- Room temperature / humidity sensor.
- Ambient light sensor.
- Sound-level sensor that stores levels, not conversations.
- Optional under-mattress movement sensor or validated contactless radar.
- Optional compatible wearable, with explicit import permission.
- Commercial smart light / speaker only if their local control and safety limits can be verified.

No particular device model is assumed compatible until tested.

## 3. Interfaces

- Internal event contract: JSON Schema, versioned.
- Local persistence: SQLite or append-only JSONL.
- Device connectivity: BLE or documented local API, depending on device.
- Export: JSON and CSV, preserving units, source, timestamp, quality and consent.
- No remote API required for core observation, environment rules or logging.

## 4. Adaptive policy

Only reversible environmental controls may be automated, and only inside a user-approved profile:
- Light: within configured brightness and schedule limits.
- Audio: user-selected content and maximum volume; default off after sleep onset unless explicitly requested.
- Climate: within user-selected temperature bounds and device manufacturer limits.
- Vibration: disabled by default; if later enabled, independent manual opt-in, conservative preset, time limit, physical stop control and no physiological claims.

Any unexpected sensor loss, conflicting readings, out-of-range value or control acknowledgement failure triggers abstention and return to the safe default state.

## 5. State machine

IDLE → CONSENT_CHECK → BASELINE_CAPTURE → QUALITY_CHECK → PLAN_PROPOSED → AUTHORIZED → ACTIVE_ENVIRONMENT → REVIEW → IDLE

Exceptional states: ABSTAIN, USER_STOP, DEVICE_FAULT and DATA_REVIEW.

## 6. Data classes

- OBSERVATION: raw device measurement.
- ESTIMATE: derived non-diagnostic value.
- PROPOSAL: suggested environmental adjustment.
- AUTHORIZATION: user permission or predefined bounded permission.
- ACTION: executed reversible environment adjustment.
- OUTCOME: subsequent measured or user-reported response.
- INCIDENT: failure, stop, unexpected response or data-quality issue.

## 7. Non-functional requirements

- Local-first; no cloud transfer by default.
- Clear sensor status and visible recording indicator.
- Manual override and immediate stop.
- Data minimization; no ambient conversation recording.
- Export and deletion controls.
- Versioned configuration and rollback.
- Reproducible synthetic tests.
- Accessible controls usable while seated / lying down.

## 8. Acceptance gates

- No adaptation without explicit consent or an existing bounded preference.
- No physiological claim from an unvalidated sensor.
- Missing data is never encoded as zero.
- All actions can be traced to a proposal, permission and device acknowledgement.
- Failure returns to safe defaults.
- No clinical diagnosis, nutrient inference or treatment administration.
