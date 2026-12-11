# CEUNIA INTER-IA Ω · Commerce CSV Pilot 1.0

**Status:** experimental branch; isolated prototype, not production-ready.  
**Market:** PyMEs / commerce. **Input:** authorized CSV catalog.  
**Safety posture:** read-only catalog; no order placement, payment, inventory mutation, customer messaging, or price changes.

## Run

Requires Python 3.10+ and standard library only.

```bash
python experiments/inter_ia_commerce/run_experiment.py
python -m unittest discover -s experiments/inter_ia_commerce/tests -v
```

## Flow

CSV ingestion → Commercial Agent → Validation Agent → Metaobserver → Punto Albedrío → CER hash-chain event.

The two agents are deterministic role implementations in this pilot. They are not separate external LLMs. The architecture exposes role contracts so model adapters can be added later without changing the decision and governance boundary.

## CSV contract

Required columns: `sku,name,price,currency,stock,active,updated_at`.

- UTF-8 CSV with header.
- `sku` unique and non-empty.
- `price` finite and >= 0.
- `stock` integer and >= 0.
- `active` must be `true` or `false`.
- `updated_at` ISO-8601 timestamp with timezone.
- Catalog is treated as read-only and its SHA-256 is recorded.
- Do not place customer names, phone numbers, addresses, or other personal data in the pilot CSV.

## Decision semantics

- `CONTINUE`: verified catalog record, fresh data, sufficient stock, and explicit permission to prepare a draft response. This does not send or confirm anything.
- `MODIFY`: a safe draft can be prepared only after correcting or qualifying a non-critical issue; the prototype currently returns a clarification / review recommendation instead of silently changing source data.
- `WAIT`: missing permission, stale catalog, or incomplete information.
- `STOP`: invalid / untrusted source, invalid catalog record, inactive item, or zero stock.

## Experimental comparison

A: manual lookup.  
B: one assistant using the same catalog snapshot.  
C: INTER-IA two-role orchestration with observer and Punto Albedrío.

Use the same scenario IDs, catalog snapshot, expected outcomes, and scoring rubric. Do not compare different data snapshots as if they were equivalent.

## Limitations

This is a deterministic orchestration and governance prototype. It does not call external AI models, connect to a real business, send messages, reserve stock, or execute transactions. A hash chain detects modification of recorded events; it does not prove that source data is true or independently authenticated.
