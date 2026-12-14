# CEUNIA Metaintelligence Unification v1

**Status:** implementation scaffold / candidate architecture  
**Base:** `main` at `ef8cb71c48b077722307bcd75d2f1457d0479e18`  
**Branch:** `integration/ceunia-metaintelligence-unification-v1`

## Purpose

Create a controlled convergence layer for specialized AIs, agents, tools, repositories and evidence systems. This is not a claim that CEUNIA is already artificial general intelligence or that any component has subjective consciousness.

## Architectural layers

1. **Capability registry:** normalized descriptions of providers, domains, skills, inputs, outputs, costs, latency, evidence and permissions.
2. **Academia simbiótica:** training and evaluation plans for each capability; competence is domain-specific and evidence-backed.
3. **Interoperability:** adapters for MCP, A2A, APIs and local tools. Adapters translate contracts; they do not bypass provider permissions.
4. **Meta-orchestration:** ranks eligible capabilities for a task using explicit policy weights, cost and latency constraints.
5. **Inter-IA coordination:** decomposes tasks, exchanges typed results, records provenance and detects shared failure modes.
6. **Meta-observation:** evaluates the system's own routing, confidence, assumptions and coordination overhead.
7. **Punto Albedrío:** consultative checkpoint returning CONTINUE, TRANSFORM or WAIT. It never grants permission or executes an action.
8. **Learning Continuum / CER:** append-only evidence, versioned policies, reproducible evaluations and integrity manifests.\n9. **Temporal & Offline Continuum:** distinct physical, organic, astronomical and informational references; local event continuity, logical clocks and reviewed synchronization.

## Temporal and offline continuity\n\nThe temporal substrate is defined in `ceunia/integration/temporal_offline_continuum.py`. It preserves physical timestamps, organic observations, astronomical anchors and informational ordering as separate domains. Its offline journal is append-only and hash-chained; synchronization only classifies events for review and never merges or transmits them automatically. See `docs/CEUNIA_TEMPORAL_OFFLINE_CONTINUUM_V1.md`.\n\nTSDO remains a formulated concept, TIFT a research line and Organic Clock a hypothesis. Equinoxes may be reproducible astronomical anchors when sourced and uncertainty-bounded. Hair/nail growth is not a precision clock. Numerical sequences remain unvalidated hypotheses and do not drive system behavior.\n\n## Universal capability contract

The initial Python contract is deliberately small and deterministic. It validates declared scope, domain, skills, availability, budget and latency. It returns a transparent ranking with reasons. It does not call external services, persist memory, train models or execute tasks.

Its scoring weights are baseline policy parameters, not empirically optimized values. They must be calibrated against held-out tasks before production use. A candidate without evidence cannot be selected for CONTINUE.

## Integration strategy

Use a **modular monolith / federated adapters** approach:

- Keep domain experiments and specialist modules independently versioned.
- Pin each candidate source by immutable commit SHA in `integration_manifest.yaml`.
- Selectively port reviewed contracts and adapters into the unified repository.
- Avoid merging whole feature branches with overlapping ancestry until their diffs, tests, licences and dependencies have been reconciled.
- Preserve PRs and source branches as provenance records.
- Add compatibility tests at each adapter boundary.

## Convergence candidates

| Component | Intended role | Treatment |
|---|---|---|
| SYNERGY Ω / PR #62 | Interoperability and coordination | Selective integration after review |
| Integration Hub / PR #69 | Inventory and governance | Selective integration after reconciliation |
| Learning Continuum / PR #74 | Evidence and replay | Adapter and evidence integration |
| Ω18–Ω20 / PR #77–#78 | Singular administration and benchmarks | Keep experiments independently versioned |
| Ω16 Metaobserver | Meta-observation research | Adapter after contract review |
| Ω-MIP v0.2 | Routing and approval protocol | Compare against universal contract before adoption |

## Non-negotiable gates

- No merge to `main` without explicit approval.
- No unreviewed license or provenance assumptions.
- No automatic tool execution from a routing recommendation.
- No self-granted permissions.
- No composite consciousness score.
- Preserve negative, null, inconclusive and unknown results.
- Separate synthetic benchmark performance from real-world effectiveness.
- Every learning update must identify source evidence, evaluator, timestamp, policy version and reproducibility status.

## Next validation sequence

1. Run unit tests and static checks.
2. Compare contract fields against SYNERGY Ω and Ω-MIP.
3. Add adapters behind explicit interfaces.
4. Build a mock multi-provider integration test.
5. Evaluate routing against fixed baseline, single-provider and no-orchestrator controls.
6. Test held-out domains, drift, shared errors, latency and total cost.
7. Publish report and artifact hashes before proposing any merge.

## Current maturity

This branch establishes a first executable contract and a pinned integration manifest. It does not yet integrate provider APIs, persistent memory, live agents, external actions, or the full source branches. CI and tests must pass before calling this scaffold validated.
