# ONECLICK — Uber passenger mobility pilot

**Status:** local prototype contract; no Uber integration or live fare access verified.  
**Date:** 2026-12-11  
**Scope:** passenger ride-hailing, not Uber Direct merchant delivery.

## Product path

1. The user expresses a mobility intent (for example, “Uber”).
2. ONECLICK asks for or obtains, with explicit permission, the pickup and destination.
3. The user reviews and confirms the exact route.
4. A provider-authorized integration may return a live quote, with source, currency, timestamp and expiry.
5. ONECLICK displays the quote and any known conditions.
6. The user separately confirms the ride request in the official provider flow, unless a documented and authorized booking API is later verified.
7. The outcome is recorded only from a provider receipt or user-confirmed result.

A request containing only “Uber” is an intent signal, not enough information to quote or book a trip. Do not infer an address from approximate location, saved history or prior trips.

## Implemented local contract

- `core/mobility.py` models a passenger-ride request and a provider quote.
- It requires distinct origin and destination references, explicit route confirmation, matching provider and route, a positive finite amount, ISO currency, a source, timezone-aware observation/expiry times and a fresh quote.
- It returns `READY_FOR_REVIEW` only. It never calls Uber, requests a driver, books, charges or claims a live quote.
- `tests/test_mobility.py` covers missing route data, missing confirmation, absent quote, provider/route mismatch, stale/expired quote, invalid amount and the non-execution invariant.
- `examples/oneclick_mobility.py` uses a clearly labelled synthetic fixture. It is not an Uber estimate.

## Provider boundary

Uber Direct is a merchant delivery/logistics product. It must not be used as evidence of access to Uber's passenger ride-hailing marketplace or consumer trip-booking capability. Until a passenger-mobility API, commercial eligibility, regional availability and credentials are verified, the provider state remains `INVESTIGACION_PENDIENTE`.

If no authorized booking API is available, ONECLICK can still prepare the route details and hand the user to the official Uber app/site. That handoff is not a booking and does not prove a ride was accepted.

## Punto Albedrío and money boundary

- The user must confirm pickup and destination before a quote is requested or shown as applicable.
- The final provider fare and the ONECLICK service fee are separate amounts.
- The proposed USD 1 ONECLICK fee is not included in the ride fare and must be disclosed before the user accepts it.
- No fee is charged merely because a user typed “Uber”; charge only after the agreed ONECLICK service has actually been delivered and the user has accepted the fee.
- No driver request, ride booking or payment occurs in this prototype.

## Acceptance criteria for a real integration

1. Written confirmation of API eligibility and passenger-ride use case.
2. Argentina/Mar del Plata availability verified by the provider.
3. Credential handling outside Git, with least privilege and rotation.
4. Live quote with explicit currency, route, source, observation time and expiry.
5. Explicit user approval of route, fare and ONECLICK fee.
6. Durable idempotency and reconciliation for uncertain booking outcomes.
7. Provider receipt and end-to-end test evidence.
8. Privacy review for precise location, retention and deletion.

A passing local test suite validates only this contract and its fixtures. It does not establish Uber API access, a real fare, production readiness or commercial operation.
