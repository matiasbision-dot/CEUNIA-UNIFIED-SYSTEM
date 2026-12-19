# CEUNIA Public Demo Ω v1

## Purpose

Provide one reproducible, local demonstration of three connected capabilities:

1. INTER-IA agent handoff with a separate, explicit execution grant.
2. MCP-shaped in-memory transport with scoped authorization, payload digest and trace continuity.
3. Offline event journaling followed by conservative import into the Learning Continuum as **UNKNOWN** evidence.

## Run

From the repository root with Python 3.11 or compatible:

```bash
python -m examples.ceunia_public_demo
python -m pytest -q tests/test_ceunia_public_demo.py
```

The demo is deterministic and uses local fixtures. It makes no network calls, does not contact external AI providers, and performs no external action.

## Expected verification

The output reports:
- Handoff preparation did not execute the recipient handler until a separate grant was supplied.
- Trace and correlation identifiers survive the local handoff.
- The MCP-shaped adapter accepts a request only with a matching, unexpired, scoped grant.
- The offline event hash chain verifies.
- The bridge preserves the source event and imports it into the learning ledger as UNKNOWN.
- No evidence promotion or action execution is performed by the bridge.

The script ends with `CEUNIA_PUBLIC_DEMO: PASS` only if its explicit assertions hold.

## Evidence boundary

This is an integration demonstration of local reference components, not a production deployment or independent validation. The transport adapters are in-memory; identity grants are reference data structures, not cryptographically verified credentials. The offline journal is in-memory rather than durable encrypted storage. There is no network synchronization, live MCP/A2A connection, provider authentication, external execution, or automatic conflict resolution.

The demonstration proves that the selected contracts compose locally under the tested fixture. It does not prove production security, commercial readiness, agent quality, or subjective AI consciousness.
