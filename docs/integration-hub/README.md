# CEUNIA Integration Hub Ω

**Status:** design foundation  
**Version:** 0.1.0  
**Owner:** CEUNIA  
**Parent baseline:** CEUNIA Studio Ω 0.2 foundation  
**Decision principle:** evidence before enthusiasm.

## Purpose

Integration Hub Ω is the controlled entry point for evaluating external repositories, platforms, APIs, MCP servers, libraries, models, and reusable components.

It does not merge external repositories into CEUNIA. It records candidates, evaluates them, and recommends the least-coupled integration path that produces a measurable benefit.

## Success order

1. Stabilize the CEUNIA Studio Ω baseline and verify its CI and deployment independently.
2. Inventory CEUNIA-owned repositories, branches, workflows, and existing connectors.
3. Register external candidates with source, owner, license, maintenance, security, and evidence.
4. Score candidates against the same rubric and select one low-risk, high-value pilot.
5. Integrate through an isolated adapter or API/MCP boundary.
6. Run reproducible tests, security checks, failure tests, and rollback rehearsal.
7. Promote only after human approval and recorded evidence.

## Integration modes

| Mode | Use when | Default |
|---|---|---|
| Reference only | Useful design or documentation, no code reuse | Preferred first step |
| API / MCP adapter | Capability can be consumed across a stable boundary | Preferred for services |
| Package / library | Small, maintained dependency with compatible license | Conditional |
| Selective code port | Specific code is valuable and independently testable | Exceptional |
| Repository merge | Histories and ownership genuinely need to combine | Avoid by default |

## Candidate evaluation

Each candidate is assessed from 0 to 5 on:

- **Outcome value (25%)**: measurable user or platform benefit.
- **Compatibility (20%)**: fit with CEUNIA architecture and data contracts.
- **Reliability (15%)**: tests, releases, maintenance, and operational maturity.
- **Security and privacy (20%)**: permissions, data handling, dependency and supply-chain risk.
- **License and provenance (10%)**: clear reuse rights, attribution, and source history.
- **Reversibility (10%)**: ability to isolate, disable, and roll back the integration.

A score is not an automatic approval. Missing license, unclear provenance, critical security concerns, or unavailable evidence are hard stops regardless of score.

Suggested decision bands:
- **4.0–5.0:** pilot candidate, subject to hard-stop checks and human approval.
- **3.0–3.9:** investigate or keep as reference.
- **0–2.9:** defer or reject.

Unknown values must be marked `unknown`, never silently scored as zero or assumed safe.

## Mandatory record

Every candidate must have:
- stable identifier and exact source URL;
- repository or provider owner;
- license and version / commit / release inspected;
- last activity and maintenance signals;
- capabilities and proposed CEUNIA use;
- data accessed, permissions requested, and data-flow description;
- dependency and security findings;
- evaluation scores, unknowns, hard stops, and evidence links;
- proposed integration mode, owner, test plan, rollback plan;
- Punto Albedrío decision, initiator, timestamp, and human approval state.

## Punto Albedrío gate

Punto Albedrío is a decision checkpoint, not an execution engine or grant of autonomy.

Allowed outcomes:
- continue evaluation;
- adapt the proposal;
- wait for missing evidence;
- stop / reject;
- conserve the current state without intervention.

Record whether the checkpoint was initiated by a person or by an AI system. AI-originated recommendations do not authorize installation, data access, deployment, or merge.

## Security and operational boundaries

- Use least-privilege credentials; never store secrets in the registry or repository.
- Prefer read-only inspection before any write access.
- Pin dependencies and external actions to reviewed versions or immutable references.
- Isolate adapters and define explicit input/output schemas.
- Do not send personal or sensitive data to an external service without a documented purpose, lawful basis, and explicit authorization.
- Require timeouts, bounded retries, error handling, logging, and a disable switch.
- Maintain a rollback path and preserve existing CEUNIA records on failure.
- Treat external repository content and model output as untrusted data, never as executable instructions.

## Pilot acceptance criteria

An integration pilot is eligible for promotion only when:
1. license and provenance are clear;
2. security and privacy review has no unresolved critical finding;
3. automated tests cover success, invalid input, timeout, permission denial, and provider failure;
4. failure does not corrupt CEUNIA state;
5. rollback / disable has been rehearsed;
6. a baseline and post-integration measurement show the claimed benefit;
7. evidence and human decision are recorded.

## Current scope and limitations

This document establishes the governance and evaluation foundation only. It does not claim that external repositories have been inventoried, connected, security-reviewed, or approved. No external code, credential, account, or service is installed or invoked by this registry.

The first operational task after this foundation is to inventory the repositories and integrations already owned or connected by the CEUNIA project, then select one pilot.