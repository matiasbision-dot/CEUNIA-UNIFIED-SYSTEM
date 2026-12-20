# CEUNIA MIDI Ω | P0 Simulator

**Status:** local deterministic simulator, no hardware I/O and no network I/O.

## Run

```bash
python -m unittest tests.test_midi_omega_coupling -v
python -m ceunia_midi_omega
```

## What is implemented

- Two-party session model with explicit states.
- Authentication gate, protocol capability overlap and isolated probe.
- Bilateral consent before authorization.
- Human approval gate for sensitive scopes.
- Latency/jitter budget check before activation.
- Revocation clears the permission set.
- Append-only in-memory SHA-256 hash-chain event ledger with tamper detection.
- Deterministic demo path (timestamps are runtime-generated).

## Important limitations

- Authentication is represented by a boolean fixture in this simulator. It is not cryptographic authentication.
- The hash chain is in-memory integrity evidence, not a signed or durable CER store.
- Musical affinity values are supplied by the test/demo caller; no audio feature extraction exists.
- MIDI ports, UMP, MIDI-CI, OSC, CV/Gate, audio and physical devices are not opened or controlled.
- The default synchronization thresholds are demo parameters, not universal standards.
- No subjective-consciousness or physical-energy claims are tested.

## P0 exit criteria covered

The test suite covers happy path, failed authentication, no common protocol, unsafe probe, unilateral consent, sensitive permissions, missing/out-of-budget synchronization, revocation, invalid transitions, ID collision, affinity range validation and ledger tampering.
