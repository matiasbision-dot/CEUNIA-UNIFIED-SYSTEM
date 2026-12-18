# ONECLICK — First Dollar Payment Gate v0.1

**Status:** implementation-ready payment specification; no live credentials or transactions configured.
**Initial market:** Argentina.
**Revenue hypothesis:** USD 1 equivalent per verified completed resolution, charged as a clearly disclosed ONECLICK service fee.

## 1. Recommended payment rail

Use **Mercado Pago Checkout Pro via Orders API** as the first Argentina candidate, subject to the founder having an eligible seller account and completing the provider's production onboarding.

Why:
- The current Mercado Pago documentation identifies Checkout Pro via Orders API as the recommended new integration path.
- The backend creates an order and receives a `checkout_url` for the customer to complete payment in Mercado Pago.
- The API requires a private Access Token on the server and an `X-Idempotency-Key` for each order attempt.
- The returned country and currency depend on the seller account's country; the Argentina example returns `ARG` and `ARS`.

Official sources:
- Checkout Pro Orders API overview: https://www.mercadopago.com.ar/developers/es/reference/online-payments/checkout-pro-orders/overview
- Create a Checkout Pro order: https://www.mercadopago.com.ar/developers/es/docs/checkout-pro-orders/create-order
- Webhook signature verification for Checkout Pro Orders: https://www.mercadopago.com.ar/developers/es/docs/checkout-pro-orders/notifications
- Payment costs and settlement options: https://www.mercadopago.com.ar/herramientas-para-vender/check-out

## 2. Charge model

The initial commercial hypothesis is **USD 1 equivalent in ARS per verified completed resolution**.

Do not hardcode an exchange rate. Before production, the owner must select and publish:
- the conversion source (or a fixed ARS tariff);
- the conversion timestamp and refresh cadence;
- whether the displayed fee includes applicable taxes;
- refund rules for failed, cancelled or partially completed resolutions;
- whether the service fee is charged separately from the merchant's goods/services.

The checkout amount must be calculated and validated on the server from a versioned tariff configuration. Never accept the amount sent by the browser as authoritative.

The fee is not charged on button press, intent recognition, an unsuccessful handoff or an unfulfilled request. It is charged only after the billable resolution event defined in the customer terms has been verified. If the business later chooses prepayment, that must be disclosed as a different billing model and include a clear refund/cancellation rule.

## 3. Backend contract

### Create checkout

`POST /api/oneclick/service-fee/checkout`

Browser input:
- `resolution_id` (opaque identifier only);
- a user session / authorization context.

Server responsibilities:
1. Load the resolution record from the trusted ledger.
2. Confirm its state is `BILLABLE_RESOLUTION_VERIFIED`.
3. Confirm no service-fee payment already exists for this resolution.
4. Read fee amount, currency and tariff version from server-side configuration.
5. Create one Mercado Pago Checkout Pro Order using a unique idempotency key.
6. Persist the Mercado Pago order ID, external reference, amount, currency, tariff version and state.
7. Return only the provider's `checkout_url` and a local payment reference.

Never accept arbitrary item names, prices, currency, merchant identity or order status from the browser.

### Payment notification

`POST /api/webhooks/mercadopago`

- Verify the provider's webhook signature according to the current official notification-security documentation.
- Treat the notification as a signal to fetch/verify the order state server-side, not as proof by itself.
- Match provider order ID, external reference, expected amount, currency and local resolution ID.
- Process duplicate notifications idempotently.
- Persist status transitions and the provider event reference.
- Mark the fee as paid only after authoritative provider status confirms payment.
- Keep merchant fulfillment state separate from ONECLICK service-fee payment state.

### Minimum state machine

`NOT_BILLABLE → BILLABLE_RESOLUTION_VERIFIED → CHECKOUT_CREATED → PAYMENT_PENDING → PAYMENT_APPROVED`

Terminal/exception states:
- `PAYMENT_REJECTED`
- `PAYMENT_EXPIRED`
- `PAYMENT_REFUNDED`
- `RECONCILIATION_REQUIRED`

A redirect back to ONECLICK is not proof of payment. A timeout is not proof of failure or success; reconcile with the provider before retrying.

## 4. Security and reliability

- Access Token and webhook secret exist only in the backend secret manager.
- Never commit credentials, tokens, private keys or buyer payment data to GitHub.
- Use HTTPS only.
- Use cryptographically random idempotency keys and durable uniqueness constraints.
- Verify webhook signatures and reject invalid or stale notifications.
- Reconcile provider status before any duplicate retry.
- Keep payment data minimal; never store raw card details.
- Maintain receipts, refund path, support contact and audit trail.
- Separate platform service-fee payment from the customer's payment to the restaurant/transport provider.

## 5. Deployment requirement

GitHub Pages serves the current static ONECLICK app. It cannot safely hold a Mercado Pago Access Token or implement a trusted payment endpoint.

A server-side runtime must be deployed separately (for example, a managed Node/Python service or edge worker) with:
- HTTPS custom endpoint;
- secret storage;
- durable database;
- webhook route;
- monitoring and logs;
- production environment separation.

The static app will call this backend only after a real resolution has been verified.

## 6. Launch checklist

- [ ] Seller account / legal billing identity confirmed.
- [ ] Mercado Pago developer application created.
- [ ] Test credentials stored in backend secret manager.
- [ ] Orders API sandbox flow passes.
- [ ] Webhook signature verification passes.
- [ ] Duplicate notification and duplicate checkout tests pass.
- [ ] Refund/cancel/reconciliation tests pass.
- [ ] USD 1 equivalent conversion or fixed ARS tariff approved and documented.
- [ ] Taxes, invoices, consumer terms, privacy notice and support/refund policy reviewed.
- [ ] Production credentials and provider approval confirmed.
- [ ] First live service-fee payment reconciled against provider dashboard and bank/account settlement.

## 7. First-dollar definition

ONECLICK has earned its first dollar only when:
1. a real user request has been fulfilled or otherwise meets the published billable-resolution definition;
2. the user was shown the service fee and terms;
3. the provider confirms payment;
4. the payment is reconciled in the local ledger and provider dashboard;
5. a receipt is available to the user.

A test payment, generated checkout URL, simulated success or opened payment page does not count as revenue.
