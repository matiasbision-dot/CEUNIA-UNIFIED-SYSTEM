# CEUNIA Ω36 — Desirable Properties and Traceability Gate

**Status:** Draft proposal / experimental module  
**Date:** 2026-12-01  
**Depends conceptually on:** CEUNIA Master Evolution v1.4  
**Evidence state:** Catalog is proposed; no property is claimed verified.

## Objective
Turn CEUNIA architecture principles into properties that can be checked. The traceability chain is:

**Property → Requirement → Architectural decision → Implementation → Test → Evidence → Human review → Evolution**

A property must be measurable, scoped, and reviewable. This catalog is CEUNIA-specific, inspired by public property-driven design approaches; it is not a claim of affiliation, endorsement, or compliance with another initiative.

## Property catalog (initial)

| ID | Property | Requirement | Verification |
|---|---|---|---|
| DP-01 | Human agency & consent | Explicit, scoped consent, future-use revocation | Consent and withdrawal tests |
| DP-02 | Privacy & minimization | Relevant data only; access, retention, redaction | Schema and privacy audit |
| DP-03 | Provenance & integrity | Source, timestamp, provenance, integrity metadata | Tamper and completeness tests |
| DP-04 | Observed/simulated separation | Keep observed, synthetic, counterfactual, inferred distinct | Mixed-source tests |
| DP-05 | Uncertainty & abstention | Wait/consult/authorize/abstain when uncertain | Decision-boundary tests |
| DP-06 | Punto Albedrío | Deliberate and separately authorize material changes | Gate and negative-authorization tests |
| DP-07 | Reversibility & bounded autonomy | Domain scope, risk boundaries, no automatic escalation | Boundary and rollback tests |
| DP-08 | Interoperability | Versioned contracts and no assumed trust | Compatibility tests |
| DP-09 | Persistent memory governance | Inspect, correct, export, redact/delete appropriately | Persistence and recovery tests |
| DP-10 | Human accountability | Reviewer and rationale for high-impact decisions | Review-path tests |
| DP-11 | Adaptive evolution | Baseline, regression, versioning, reversibility | Paired evaluation and rollback |
| DP-12 | Relational consent | Group signals consented; no social-worth inference | Consent/privacy tests |
| DP-13 | Security | Explicit trust boundaries, key handling, auth, hostile inputs | Threat model and security tests |
| DP-14 | Observability | Traceable decisions with data minimization | Trace completeness audit |

## Evidence statuses

- **PROPOSED:** defined, not implemented.
- **IMPLEMENTED:** code exists; not necessarily tested.
- **TESTED:** tests pass in a named environment/run; this does not imply external validity.
- **VERIFIED:** evidence reviewed and accepted against a stated verification method. Verified requires observed evidence; synthetic-only evidence cannot qualify.
- **BLOCKED:** cannot be assessed because a dependency, permission, or evidence gap prevents review.

Status changes require evidence references and review. Evidence must distinguish observed and simulated data. This module does not infer truth from a hash or from model confidence.

## Audit behavior
The audit reports catalog size, status counts, missing evidence, simulated-only evidence, mixed observed/simulated evidence, review-required items, and candidates eligible for human review. It deliberately has no mechanism to grant execution, change permissions/autonomy, or update a model.

## Punto Albedrío control
A property becoming TESTED or VERIFIED does not authorize execution or policy change. The gate only identifies records eligible for review. Human authorization is separate and must be explicit, scoped, and traceable.

## Known limitations
- Initial properties and verification methods are design proposals, not calibrated requirements.
- Evidence IDs and source refs are not authenticated by this module.
- No external timestamping, cryptographic signature verification, persistent audit database, workflow automation, or production integration.
- This is a traceability utility, not a certification engine.
- Passing unit tests would validate the module behavior, not CEUNIA as a whole.

## Next validation steps
1. Run tests in CI and inspect results.
2. Review the property catalog with a human.
3. Refine requirements into acceptance criteria for modules Ω12–Ω19.
4. Add contract tests and evidence links only when real artifacts exist.
5. Keep property status honest and never promote from simulated-only evidence to VERIFIED.


## Current implementation status — 19-12-2026

The traceability utility itself is now implemented and tested locally. Its 14 default property records intentionally remain `PROPOSED`. A passing test suite for the registry validates the registry's behavior, not whether CEUNIA satisfies any of the 14 properties. No property is promoted to `VERIFIED` by this integration.
