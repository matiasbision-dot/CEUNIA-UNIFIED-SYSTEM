# CEUNIA Commercial Metrics v1

This module turns the commercial funnel into inspectable metrics without confusing quoted pipeline, invoices and cash actually received.

## Files
- `commercial/monetization_metrics.py`: validated opportunity model, CSV-row parser and summary calculations using Python Decimal.
- `commercial/monetization_pipeline_template.csv`: blank/example schema for manual tracking.
- `tests/test_monetization_metrics.py`: unit tests for currency separation, duplicates, collection limits, cash-cycle dates and contribution margin.

## Core definitions
- Quoted pipeline: sum of quoted amounts; not revenue.
- Invoiced revenue: sum of issued invoices; not cash.
- Collected revenue: sum of money actually collected.
- Contribution margin on collected: collected revenue minus direct attributable costs.
- Proposal-to-win rate: won opportunities divided by opportunities at proposal/won/lost stage.
- Cash cycle: average calendar days from proposal date to first cash date, only where both dates exist.

All amounts in a report must use one currency. ARS and USD must be reported separately. Taxes, refunds, FX conversions, payment processor settlement and accounting recognition require separately defined treatment before use for statutory reporting. This is a management metric, not accounting or tax advice.

## Operating rule
Update one record per opportunity. Never count a demo, letter of intent, credit, quote or unpaid invoice as collected revenue. Avoid storing unnecessary personal data; use internal opportunity IDs. The module is local and does not connect to CRM, bank accounts, invoicing systems or payment providers.

## Validation
Run:
`python -m unittest tests.test_monetization_metrics -v`

The repository CI also discovers the tests via `python -m unittest discover -s tests -v`.
