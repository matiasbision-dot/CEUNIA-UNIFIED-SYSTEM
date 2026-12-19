# CEUNIA Specialist Agent Registry v1

**Status:** implemented as a deterministic logical registry. Not a live agent deployment.

## Purpose

Give every known workstream and indexed conversation front one primary specialist, with optional support specialists, and make the routing decision reproducible. This is the first executable foundation for the specialist-agent assignment approved by the project owner.

## Components

- `core/agent_assignments.py`: 28 role profiles (four governance/core roles plus 24 domain specialists), 18 known chat-front assignments, deterministic task routing, and a machine-readable snapshot.
- `tests/test_agent_assignments.py`: checks uniqueness, references, deterministic routing, unknown-chat behavior, escalation and honest runtime status.

## Assignment semantics

A chat assignment identifies a logical owner. It does not attach a bot to a ChatGPT conversation, read all account conversations, or create a persistent background worker. The current inventory covers 18 conversation fronts known to the project context; it is not a complete account-wide chat inventory.

Task routing chooses the lowest-ID registered specialist advertising the requested skill. Unknown skills go to AG-00 with `needs_routing`; the system does not fabricate a specialist match.

## Runtime and evidence boundary

The registry explicitly reports:
- deployed agent instances: 0;
- provider connections: 0;
- remote execution: disabled.

A role becomes a deployed/active agent only after a separately configured runtime has an identifiable healthy instance, a provider/tool connection, an authorized task, and a traceable result. A simulated identity or registry entry never counts as a live agent.

## Next integration stages

1. Connect the registry to the existing SYNERGY Ω task-envelope and trace contracts.
2. Persist assignment state with an approved store and append CER events.
3. Add a provider adapter behind explicit authorization and cost limits.
4. Run a three-role pilot with independent reviewer and failure injection.
5. Expand concurrency only after quality, cost, privacy, recovery and safety gates pass.

No merge to `main`, provider connection, payment, deployment or external action is performed by this change.
