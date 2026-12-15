# MEIC Ω Runtime Integration

**Status:** integrated runtime prototype; pending CI and scenario validation.

MEICStaff composes the existing CEUNIA meta-observer, third-order operational
observation frame, multipotential Punto Albedrío evaluator, and in-memory
record store. The call flow is:

1. Receive an explicit observed state, observer method, assumptions, context,
   self-model, and meta-observation.
2. Record the observation through CEUNIAMetaObserver.
3. Evaluate the candidate trajectories through evaluate_trajectories.
4. Persist the observation and decision record through CEUNIAMemory.
5. Return an assessment. No action is executed.

## Integration boundary

- This is a runtime composition layer, not yet a persistent production service.
- Memory is the existing in-memory implementation; restart durability is not
  provided by this adapter.
- Human review remains required for high-risk, uncertain, external,
  irreversible, or reserved actions.
- The component does not grant permissions, call external providers, or deploy
  policies.
- Third-order observation is an operational model and does not establish
  subjective consciousness.

## Tests

Run the full repository test suite with:

```bash
python -m unittest discover -s tests -v
```
