# ONECLICK Voice-First MVP v1.0

**CEUNIA · minimum instruction, maximum useful resolution**

## What is implemented in this branch
- Voice-first mobile interface: one primary tap starts a single Spanish (Argentina) speech capture.
- Text remains an optional fallback.
- Local deterministic standard resolver for:
  - `pizza` → one standard mozzarella pizza.
  - `combo cuatro` / `combo 4` → McDonald's Big Mac + large Coca-Cola + medium fries, as a founder-defined pilot convention.
- Location is requested only after a delivery-intent standard is resolved. Coordinates remain in browser memory and are not sent to a server in this prototype.
- PWA manifest and service worker for installable/offline shell.
- No third-party analytics, no external order submission, no payment collection.

## Important limits
This is a working voice-and-intent prototype, **not yet a transactional marketplace**. It does not:
- query live menus, prices, inventory, delivery coverage or ETAs;
- submit orders, book rides or contact a merchant;
- collect payment or charge the proposed USD 1 fee;
- guarantee speech recognition in every browser (Web Speech API support varies).

The McDonald's Combo 4 definition is the founder's pilot convention, not a claim that every country or branch uses the same number or menu composition. A provider must validate the live local menu and final price before checkout.

## Run locally
Serve this folder over HTTPS or localhost, then open `index.html`. Microphone and geolocation permissions require a secure context in supported browsers.

## Payment path

See [PAYMENT-AND-FIRST-DOLLAR.md](PAYMENT-AND-FIRST-DOLLAR.md) for the proposed Mercado Pago Checkout Pro Orders API path, server-side security, webhook reconciliation and the first-dollar acceptance criteria.

## Next gate to first paid resolution
1. Select a provider that authorizes consumer-side catalog/order integration in Argentina.
2. Obtain a live menu and availability feed with documented source and freshness.
3. Implement a server-side order adapter with idempotency, signed webhook verification and reconciliation.
4. Choose payment rail and merchant-of-record arrangement; never place secret keys in this repository or browser.
5. Configure an explicit USD 1 (or locally compliant equivalent) service fee, tax treatment, refund policy and receipt.
6. Run sandbox tests, then one supervised real transaction after account, legal and user authorizations are in place.

**Revenue hypothesis:** charge the service fee only on a verified completed resolution, not on button press or failed handoff. Price and unit economics remain unvalidated.
