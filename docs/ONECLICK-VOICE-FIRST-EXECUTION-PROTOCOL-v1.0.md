# ONECLICK Voice-First Execution Protocol v1.0

**Date:** 2026-12-18  
**Status:** Product decision / implementation specification  
**Product:** ONECLICK, powered by CEUNIA  
**Audience:** Product, engineering, integration and pilot operations

## 1. Product decision

ONECLICK is a consumer-facing, voice-first intent-to-resolution interface.

**Core promise:** One button. One intention. One resolution.

The primary interaction is a single prominent voice button. Text is an accessible alternative, not the default interaction. The user may express a service or goal in very few words (for example, “Uber”, “comida”, “hotel”, “farmacia” or “envío”). ONECLICK interprets the intention, obtains only the context required, selects an authorized execution path and reports the actual result.

ONECLICK is not primarily a merchant SaaS product or a catalog-first marketplace. Merchants, service providers, platforms and operators are fulfillment infrastructure. The consumer is the primary user.

## 2. Standing preferences and delegated authority

The user may configure reusable preferences once:
- default pickup location behavior (current device location, saved place, or ask);
- common destinations and aliases;
- preferred provider and service tier;
- accessibility, language and communication preferences;
- payment methods held by the authorized payment provider (never raw credentials in CEUNIA);
- per-action spending caps and other limits;
- which categories may be initiated automatically and which require confirmation.

A saved preference is not blanket consent. Authorization must be explicit, scoped, revocable and checked at execution time.

**Default behavior:** act without repetitive questions when the intent is unambiguous, the required details are available, the provider integration permits the action, and the action falls within the user's previously authorized limits.

Ask only when a required detail is missing or conflicting, the price/terms exceed the configured limits, the provider requires an additional confirmation, or the action is consequential and not covered by the user's standing authorization.

## 3. Reference interaction

1. User presses the ONECLICK voice button.
2. Speech is transcribed and interpreted into a structured intent.
3. CEUNIA resolves the minimum necessary context, including current location only when required and permitted.
4. The intent engine checks ambiguity, confidence, constraints and user preferences.
5. Punto Albedrío evaluates risk, reversibility, permissions and whether clarification or confirmation is required.
6. The provider router checks actual availability and the permitted integration path.
7. ONECLICK executes through an authorized adapter, opens the provider's official app/site, or offers a transparent fallback.
8. The system reports the verified state: submitted, accepted, processing, unavailable, failed, or awaiting user action.
9. CER records the intent, permission basis, source, timestamps, provider response and outcome, minimizing personal data.

## 4. Example: “Uber”

The phrase “Uber” means: initiate the user's configured ride-request flow, using current pickup location where authorized and a saved destination or a minimal clarification if no destination can be resolved.

The system must not claim a vehicle has been booked merely because it opened Uber or generated a deep link. Distinguish:
- intent recognized;
- location resolved;
- ride parameters prepared;
- Uber app/web flow opened;
- ride request submitted;
- ride accepted / driver assigned;
- trip completed.

A deep link can prefill pickup, drop-off and product information and launch the Uber rider experience. It does not, by itself, guarantee silent booking, live fare/ETA retrieval or driver availability.

A direct API request is a separate integration path. Uber's public developer documentation says rider API production access requires approval; ride-request endpoints require user authorization and privileged scope. Therefore automatic booking without a per-ride confirmation is a later capability, conditional on Uber granting the necessary access and the user granting scoped authorization.

Official references:
- https://developer.uber.com/docs/riders/ride-requests/tutorials/deep-links/introduction
- https://developer.uber.com/docs/riders/introduction
- https://developer.uber.com/docs/riders/ride-requests/introduction
- https://developer.uber.com/docs/riders/ride-requests/tutorials/api/curl

## 5. Provider-neutral architecture

- **ONECLICK Voice UI:** single action button, optional text input, concise spoken feedback.
- **Speech and Intent Gateway:** speech-to-text, language detection, intent hypotheses and confidence.
- **CEUNIA Intent Engine:** normalized goal, outcome, constraints, preferences and affected parties.
- **Context Resolver:** location, saved places and relevant user settings, with purpose limitation.
- **Punto Albedrío / Risk Gate:** permission, ambiguity, cost, reversibility and confirmation policy.
- **Provider Capability Registry:** distinguishes API, deep link, official web/app handoff, human-assisted fulfillment and unavailable paths.
- **Provider Adapters:** isolated integrations; no assumption that one provider's API grants access to another product or marketplace.
- **Execution Ledger / CER:** event-level provenance, state transitions, evidence and outcome.
- **Learning Loop:** evaluates measured task success, latency, errors and user corrections; does not infer subjective consent.

## 6. MVP boundary

The first pilot should validate the complete voice-to-resolution loop in a limited geography and with a small number of service categories and authorized providers.

MVP capabilities:
- one-tap voice capture;
- optional text input;
- Spanish-first intent recognition, designed for multilingual extension;
- device location permission and clear fallback;
- saved preferences and destinations;
- provider capability checks;
- official deep-link handoff where no approved API exists;
- explicit state reporting and CER traceability;
- human-assisted fallback for unsupported actions.

Do not claim global coverage simply because the interface can obtain location worldwide. Coverage is determined by each provider's service area, local availability, contractual permission and integration capability.

## 7. Non-negotiable safeguards

- Never infer payment consent or legal authorization from a spoken service name alone.
- Never silently exceed configured spending, destination or category limits.
- Never expose or store raw payment credentials in the CEUNIA repository.
- Minimize location collection and use it only for the stated purpose.
- Distinguish estimates, cached data, provider-confirmed availability and completed transactions.
- Make cancellation, revocation and correction accessible.
- Record failures and unavailable providers honestly; do not fabricate completion.

## 8. Pilot success metrics

Measure:
- time from button press to intent resolution;
- percentage of intents completed without clarification;
- clarification rate and correction rate;
- provider handoff success;
- actual transaction completion rate;
- price and ETA accuracy where provider data is available;
- failed, duplicate and abandoned actions;
- user satisfaction and repeat usage;
- authorization violations (target: zero).

The north-star metric is **verified resolutions per user effort**, not raw voice requests.

## 9. Delivery sequence

1. Audit and reuse the existing intent, proposal, confirmation, live-data and adapter modules.
2. Build the voice-first interaction shell and structured intent contract.
3. Implement preference profiles, scoped permissions and spending limits.
4. Add a provider capability registry and one end-to-end provider adapter.
5. Validate the Uber deep-link path without representing it as automatic booking.
6. Request/verify production API eligibility before attempting server-side ride booking.
7. Run a supervised local pilot; measure outcomes before expanding categories or geography.

## 10. Product principle

**The person expresses the intention. CEUNIA resolves the path. The user retains the freedom to authorize, limit, interrupt or revoke the action.**

ONECLICK should minimize expression and friction without minimizing agency, evidence or accountability.
