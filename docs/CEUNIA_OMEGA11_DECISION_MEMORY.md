# CEUNIA Ω11 — Memoria evolutiva de decisiones

## Objective
Create a structured, append-only decision episode ledger and a descriptive recurrence report. Ω11 connects reviewed decision records over time without silently turning repetition into learning or policy change.

## Episode fields
- Episode and decision identifiers
- Context tag
- Action and human-reviewed outcome
- Evidence identifiers
- Reviewer, review timestamp, and notes

## Analysis
Groups recurring signatures by context, action, and reviewed outcome. Reports counts and episode identifiers only. A recurrence is a candidate for human examination, not proof of causal effectiveness, correctness, or generalization.

## Guardrails
- No automatic learning candidates are promoted.
- No model/policy updates, permission changes, autonomy changes, or external actions.
- Duplicate episode IDs are rejected.
- Export explicitly discloses that persistence and cryptographic integrity are not provided by this module.

## Limitations and next validation
This implementation is an in-memory prototype. Production memory requires a separately reviewed storage layer, access controls, retention/deletion policy, provenance, tamper-evident hashes, backups, and independent validation. No human data collection or pilot is authorized by this PR.


## Estado y límites
Memoria append-only en RAM. La recurrencia es descriptiva y no causal; no existe persistencia durable, hash chain, timestamping externo ni autenticación del revisor. Los registros exportados requieren controles de acceso y retención del sistema que los consuma. No hay aprendizaje automático ni cambios de permisos/autonomía.
