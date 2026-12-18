# ONECLICK Voice-First Execution Protocol v1.0

**Date:** 2026-12-18  
**Status:** Product decision / implementation specification  
**Product:** ONECLICK, powered by CEUNIA  
**Audience:** Product, engineering, integration and pilot operations

## 1. Product decision

ONECLICK is a consumer-facing, voice-first intent-to-resolution interface.

**Core promise:** One button. One intention. One resolution.

The primary interaction is a single prominent voice button. Text is an accessible alternative, not the default interaction. The user may express a service or goal in very few words (for example, “Uber”, “pizza”, “hotel”, “pharmacy” or “delivery”). ONECLICK interprets the intention, obtains only the context required, selects an authorized execution path and reports the actual result.

ONECLICK is not primarily a merchant SaaS product or a catalog-first marketplace. Merchants, service providers, platforms and operators are fulfillment infrastructure. The consumer is the primary user.

**Design principle: minimum instruction, maximum useful result.** The system should infer conventional, low-risk defaults from the expressed intent and relevant authorized context instead of burdening the user with avoidable questions.

## 2. Default interpretation contract: “pizza”

A short service or product word invokes a declared conventional default, not an open-ended questionnaire.

Example:
- User says: “Pizza.”
- Default interpretation: one standard mozzarella pizza.
- Fulfillment location: the user's current device location, if location permission is active and the service can deliver there.
- Provider and operational details: use the configured provider and standing preferences, or the best eligible authorized option under the user's rules.
- The system proceeds without asking whether the user meant mozzarella, when that is the published default.

If the user wanted Neapolitan pizza but said only “pizza”, the system has followed the declared default. This is not an intent-recognition failure. The user can correct the assumption, choose another variant, or configure a different default for future requests.

This convention must be transparent and configurable. Defaults must be documented per category and locale; “standard” must not be treated as universal when local conventions differ.

### 2.1 Priority order

Resolve a request using this precedence:
1. Explicit instruction in the current request.
2. Relevant user-defined preference or saved default.
3. Applicable safety, dietary, accessibility, legal and provider constraints.
4. Declared local/category standard.
5. Best eligible option under the user's configured limits.

A known allergy, dietary restriction, accessibility need or explicit exclusion overrides a generic default. If a safe and authorized option cannot be established, ask a focused question or abstain rather than guessing.

### 2.2 When to ask

Do not ask questions merely to collect optional preferences. Ask only when:
- a required detail is missing and cannot be safely inferred;
- two plausible interpretations materially change the outcome;
- a known constraint conflicts with the default;
- price, terms or destination exceed configured limits;
- provider rules require confirmation;
- the action is not covered by the user's explicit standing authorization.

The goal is not zero questions at any cost. It is the fewest necessary questions while preserving a correct, safe and authorized result.

### 2.3 Semantic economy and non-redundancy

ONECLICK must understand ordinary language at the level of a competent human conversational partner. It must not require users to repeat information already contained in the category's declared meaning.

For the configured locale and category:
- “Pizza” means the declared standard pizza, which in the initial pilot is mozzarella.
- “Pizza de mozzarella” expresses the same intent and must not trigger a different flow or be treated as a more complete instruction.
- A modifier such as “napolitana”, “sin queso”, “grande” or “dos” is meaningful only because it changes the default variant, ingredients, size or quantity.
- The system must not ask “¿de qué gusto?” when the standard is already defined and no contrary preference or constraint is known.

This is **semantic economy**: extract the maximum actionable meaning from the minimum user expression, using shared conventions and relevant context. Do not mistake verbosity for precision. Do not collect or request data that does not materially improve the resolution.

The user may correct a default at any time. Corrections update the current request immediately; persistent preference learning requires an appropriate user-controlled setting or permission. CER records the applied default and any correction so the team can measure whether the convention is working.



### 2.4 Founder-defined local standard: McDonald's Combo 4

For the initial CEUNIA pilot, the spoken expression **“combo cuatro”** or **“combo 4”** resolves to the following user-defined standard:
- 1 Big Mac;
- 1 large Coca-Cola;
- 1 medium fries.

This is a pilot convention supplied by the founder, not a claim that Combo 4 has the same composition in every country, menu revision or restaurant. Before any paid order, the local provider catalog must confirm item identity, availability, substitutions, final price and applicable terms. If the current catalog does not match this convention, ONECLICK must not silently substitute a different meal; it should show the mismatch and ask only for the decision needed to proceed.

## 3. Standing preferences and delegated authority

The user may configure reusable preferences once:
- default pickup/delivery location behavior (current device location, saved place, or ask);
- common destinations and aliases;
- standard product variants and quantities by category;
- preferred provider and service tier;
- accessibility, dietary, language and communication preferences;
- payment methods held by the authorized payment provider (never raw credentials in CEUNIA);
- per-action spending caps and other limits;
- which categories may be initiated automatically and which require confirmation.

A saved preference is not blanket consent. Authorization must be explicit, scoped, revocable and checked at execution time.

**Default behavior:** act without repetitive questions when the intent is sufficiently clear under the declared defaults, required details are available, the provider integration permits the action, and the action falls within the user's previously authorized limits.

A phrase such as “pizza” establishes the intended category and invokes its declared default. It does not, by itself, authorize a charge. Payment and fulfillment may proceed automatically only under a valid, previously granted authorization covering that category, provider, amount limit and relevant conditions.

## 4. Reference interaction

1. User presses the ONECLICK voice button.
2. Speech is transcribed and interpreted into a structured intent.
3. CEUNIA resolves the minimum necessary context, including current location only when required and permitted.
4. The intent engine applies current instructions, saved preferences, constraints and declared defaults.
5. Punto Albedrío evaluates ambiguity, risk, reversibility, permissions and whether clarification or confirmation is required.
6. The provider router checks actual availability and the permitted integration path.
7. ONECLICK executes through an authorized adapter, opens the provider's official app/site, or offers a transparent fallback.
8. The system reports the verified state: submitted, accepted, processing, unavailable, failed, or awaiting user action.
9. CER records the intent, assumptions/default applied, permission basis, source, timestamps, provider response and outcome, minimizing personal data.

## 5. Example: “Uber”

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

## 6. Provider-neutral architecture

- **ONECLICK Voice UI:** single action button, optional text input, concise spoken feedback.
- **Speech and Intent Gateway:** speech-to-text, language detection, intent hypotheses and confidence.
- **CEUNIA Intent Engine:** normalized goal, outcome, constraints, preferences and affected parties.
- **Default Resolver:** category/locale defaults, preference precedence and assumption trace.
- **Context Resolver:** location, saved places and relevant user settings, with purpose limitation.
- **Punto Albedrío / Risk Gate:** permission, ambiguity, cost, reversibility and confirmation policy.
- **Provider Capability Registry:** distinguishes API, deep link, official web/app handoff, human-assisted fulfillment and unavailable paths.
- **Provider Adapters:** isolated integrations; no assumption that one provider's API grants access to another product or marketplace.
- **Execution Ledger / CER:** event-level provenance, assumptions, state transitions, evidence and outcome.
- **Learning Loop:** evaluates measured task success, latency, errors, corrections and default performance; does not infer subjective consent.

## 7. MVP boundary

The first pilot should validate the complete voice-to-resolution loop in a limited geography and with a small number of service categories and authorized providers.

MVP capabilities:
- one-tap voice capture;
- optional text input;
- Spanish-first intent recognition, designed for multilingual extension;
- device location permission and clear fallback;
- saved preferences and category defaults;
- provider capability checks;
- official deep-link handoff where no approved API exists;
- explicit state reporting and CER traceability;
- human-assisted fallback for unsupported actions.

Do not claim global coverage simply because the interface can obtain location worldwide. Coverage is determined by each provider's service area, local availability, contractual permission and integration capability.

## 8. Non-negotiable safeguards

- Never infer payment consent or legal authorization from a spoken service name alone.
- Never silently exceed configured spending, destination or category limits.
- Never expose or store raw payment credentials in the CEUNIA repository.
- Minimize location collection and use it only for the stated purpose.
- Distinguish estimates, cached data, provider-confirmed availability and completed transactions.
- Make cancellation, revocation and correction accessible.
- Record failures and unavailable providers honestly; do not fabricate completion.
- Do not let a generic default override a known allergy, restriction, accessibility need or explicit user instruction.

## 9. Pilot success metrics

Measure:
- time from button press to intent resolution;
- percentage of intents completed without clarification;
- clarification rate and correction rate;
- default acceptance and default override rates by category;
- provider handoff success;
- actual transaction completion rate;
- price and ETA accuracy where provider data is available;
- failed, duplicate and abandoned actions;
- user satisfaction and repeat usage;
- authorization violations (target: zero).

The north-star metric is **verified resolutions per user effort**, not raw voice requests.

## 10. Delivery sequence

1. Audit and reuse the existing intent, proposal, confirmation, live-data and adapter modules.
2. Build the voice-first interaction shell and structured intent contract.
3. Implement preference profiles, scoped permissions, category defaults and spending limits.
4. Add a provider capability registry and one end-to-end provider adapter.
5. Validate the Uber deep-link path without representing it as automatic booking.
6. Request/verify production API eligibility before attempting server-side ride booking.
7. Pilot a simple food-order default (“pizza” → standard mozzarella) with an authorized fulfillment partner, location validation, price cap and pre-authorized payment or explicit confirmation.
8. Run a supervised local pilot; measure outcomes before expanding categories or geography.

## 11. Product principle

**The person expresses the intention. CEUNIA resolves the path. The user retains the freedom to authorize, limit, interrupt or revoke the action.**

**Minimum instruction. Maximum useful result.** ONECLICK should minimize expression and friction without minimizing agency, evidence or accountability.
