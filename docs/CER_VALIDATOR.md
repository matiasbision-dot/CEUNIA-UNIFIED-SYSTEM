# CER Reference Validator

Run from the repository root:

```bash
python scripts/validate_cer.py examples/cer/valid-minimal.json
python -m unittest tests.test_cer_validator -v
```

The standard-library validator checks the minimum CER v1 envelope and selected
field constraints. It is intentionally not described as a complete JSON Schema
validator or cryptographic verifier. Use a Draft 2020-12 JSON Schema validator
for full schema conformance. Hashes do not establish truth, authorship or trusted
time. Independent review remains necessary for evidence claims.
