# CEUNIA Ω12 — Memoria verificable

## Implemented prototype
SQLite-backed persistent event store with canonical JSON payloads, SHA-256 payload hashes, and a sequential hash chain. Each event commits to its identifier, type, UTC timestamp, payload hash, and prior event hash.

## Operations
- Append event with unique ID.
- Read event and payload.
- Verify the full local chain and stored payload hashes.
- Export a verification manifest.
- Redact payload content while retaining event/hash metadata and a redaction record.

## Privacy and integrity trade-off
Redaction removes the payload row at the application/database level while preserving its hash metadata so chain verification can continue. This does not establish secure physical erasure from SQLite pages, WAL files, backups, or storage media. Production deployment needs an independently reviewed deletion and retention design.

## Security boundaries
SHA-256 hash chaining detects accidental or unauthorized changes only when the verifier and trusted chain head are protected. It is not a digital signature, trusted timestamp, external anchoring, or defense against a privileged attacker who can rewrite the database and recompute the chain. Use access controls, encryption, backups, external anchoring, and signed checkpoints before production.

## Status
Prototype code and unit tests in this draft PR. No CI result, production deployment, human-data pilot, or authorization is implied. No model/policy/permission/autonomy changes occur.


## Estado y límites actualizados
El prototipo está integrado como almacenamiento local SQLite con hash chain y pruebas de tamper detection. El registro de redacción vive en una tabla separada y no está incluido en el hash de cada evento; por tanto, la prueba de redacción no es una certificación independiente. Redactar elimina la fila de payload a nivel de aplicación, pero no demuestra borrado físico seguro de páginas, WAL, backups o medios. No hay firma, timestamp confiable externo ni protección contra un administrador privilegiado que reescriba la base y recalcule hashes.
