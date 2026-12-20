# CEUNIA Metaautomation & ONECLICK Universal Workflow Engine Ω v1.0

**Date:** 2026-12-20  
**Owner / originator:** Néstor Matías de la Peña  
**Status:** Architecture and bounded reference implementation  
**Repository:** CEUNIA-UNIFIED-SYSTEM

## Executive definition

CEUNIA is positioned as an evolutionary meta-automation system: it helps people transform intentions into working systems by discovering, designing, composing, integrating, verifying and improving the workflows and automations required to achieve an outcome.

ONECLICK is the universal intent interface. Its Universal Intent-to-Outcome Engine (UIOE) compiles a sufficiently clear intention into a typed, inspectable workflow graph. The engine plans; authorized execution adapters perform operations. A generated plan is not evidence that an external action occurred.

**Promise:** One intention. The necessary process coordinated. A verifiable result.

## 1. Human value and procedural friction

The system separates three domains:

1. **Create:** imagination, research, innovation, craft, judgment, product/service identity and discovery of human needs.
2. **Enable:** forms, registrations, configuration, integrations, data movement, scheduling, repetitive coordination and operational requirements.
3. **Connect:** customer relationships, listening, empathy, trust, personalization and the lived experience of a product or service.

CEUNIA seeks to reduce avoidable friction in the enabling layer so that people can spend more attention on creation and meaningful human contact. It must not erase necessary safeguards. Before automating a procedure, classify it as: eliminate, simplify, integrate, automate, or retain with a lower-friction control.

Human approval remains necessary for actions involving money, legal commitments, sensitive data transfers, irreversible changes, external publication, or any action outside explicit delegated authority.

## 2. Product and operating model

### CEUNIA agency
The agency discovers real customer problems, maps the process from intention to outcome, identifies repetitive friction, scopes a measurable pilot, implements the solution and records reusable patterns. It sells outcomes and operational improvement, not AI for its own sake.

Initial hypotheses to validate through interviews and paid pilots:
- SMB commerce and distribution: order intake, inventory, supplier coordination, customer support.
- Professional services: intake, document preparation, scheduling, proposals and follow-up.
- Real estate / construction: lead handling, document workflows and coordination.
- Hospitality: reservations, orders and customer communications.
- Digital creators and founders: websites, applications, repositories and publishing.
- Larger organizations: workflow integration, agent orchestration, observability and governance.

These are market hypotheses, not verified demand claims. Prioritize by pain frequency, measurable time/cost, repeatability, integration access, buyer urgency and safe pilot feasibility.

### ONECLICK
A single voice/text entry point. Users express the desired outcome in natural language. The interface should request only essential missing information, use declared defaults transparently, and never treat inferred intent as consent.

### Reusable capability library
Store versioned workflow templates, skills, connectors, policies, tests, acceptance criteria and evidence. Reuse only components whose version, permissions, compatibility and evidence status are known.

## 3. Universal Intent-to-Outcome Engine (UIOE)

The UIOE is a workflow compiler, not a magical universal executor.

Pipeline:
1. Capture intention and source evidence.
2. Resolve intent, confidence, constraints and affected parties.
3. Discover candidate capabilities and provider adapters.
4. Compile an explicit directed acyclic graph (DAG) of tasks.
5. Optimize: remove redundant steps, simplify requirements, reuse verified skills.
6. Evaluate permissions, risk, dependencies and approval gates.
7. Execute through authorized adapters (separate runtime responsibility).
8. Verify acceptance criteria using observable evidence.
9. Record the run in CER and learn from outcomes with versioned review.

Each task in the target runtime should define: stable ID, capability, typed inputs and outputs, dependencies, adapter, side-effect class, approval requirement, retry/idempotency policy, timeout, acceptance test and evidence reference. The current reference compiler implements task identity, capability, description, dependencies, adapter, side-effect class, approval flag and acceptance text. Typed runtime contracts, retry/idempotency, timeouts and evidence references remain explicit next-stage work, not silently implied functionality.

### Initial workflow templates
- **Create and publish a website:** clarify purpose/content → define structure → design → build → test → configure hosting/domain → publish with authorization → verify public URL.
- **Automate a commerce operation:** map order lifecycle → identify source systems → define data contracts → build intake/routing/inventory/notification adapters → test with synthetic data → pilot with operator approval → measure.
- **Create and deploy a software repository:** requirements → scaffold → implement → test → security/dependency review → prepare PR → human review/merge → deploy only when authorized → verify release.

A taxi, food order, booking or payment workflow is a separate provider-specific skill. It must not be represented as available until regional coverage, API access, commercial terms, credentials, permissions and end-to-end evidence are verified.

## 4. Reference implementation scope

This release adds a deterministic, offline workflow compiler with three explicit templates: website creation, commerce automation and software repository delivery. It validates task identifiers, dependencies and acyclic ordering; identifies tasks that require human approval; and produces a SHA-256 plan fingerprint.

Intent resolution uses normalized phrase boundaries. Ambiguous multi-domain requests and unknown workflows return discovery-required rather than selecting an arbitrary template. The compiler does not accept unused context parameters: missing context must be gathered by the orchestration layer before compiling a plan.

It does not call providers, create accounts, publish websites, charge payments, send messages, merge code or deploy applications. This bounded behavior is deliberate.

## 5. Governance and CEUNIA integration

- **Intent Engine:** resolve intention and uncertainty; intent is not authorization.
- **Attention ↔ Intention:** intention orients attention; attention can refine intention.
- **Metaobserver / Punto Albedrío:** inspect the plan and pause for a human decision where required.
- **INTER-IA:** route tasks to compatible, authorized tools and agents.
- **Execution Engine:** enforce permissions, idempotency, retries, timeouts and reconciliation.
- **CER:** record intent, plan version/hash, approvals, execution evidence, verification and outcome.
- **Living Graph Ω:** connect reusable workflows, capabilities, constraints and lessons.
- **Learning loop:** propose improvements; validate them with tests and controlled pilots before promoting versions.

## 6. Commercial model

1. Discovery and workflow-friction assessment.
2. Fixed-scope implementation / integration project.
3. Managed optimization and support subscription.
4. ONECLICK platform subscription or usage-based access when the runtime, support and provider network are ready.

Do not promise universal coverage, autonomous completion or production integrations without evidence. Commercial proposals must state scope, dependencies, data handling, acceptance tests, exclusions and customer responsibilities.

## 7. Measurement

Track per workflow and customer:
- Time-to-outcome.
- Human steps removed or simplified.
- Verified completion rate.
- Rework and failure rate.
- Human approval rate and reasons.
- Cost per verified outcome.
- Reuse rate of tested capabilities.
- Customer satisfaction and preserved human-contact quality.
- Creative / customer-facing time released, measured where practical.

The primary north-star is **cost and time to a verified outcome**, with safety, quality and user agency as hard constraints.

## 8. Delivery roadmap

**P0 — Foundation:** publish architecture, compiler contract, three templates and automated tests.  
**P1 — Agency pilots:** interview target customers; select one repeatable workflow; baseline current time, cost and error rate; implement a bounded pilot.  
**P2 — Runtime:** add adapter registry, capability discovery, policy engine, approval UX, durable run ledger, typed task contracts, idempotency and observability.  
**P3 — ONECLICK MVP:** voice/text intake, intent resolution, plan preview, essential clarification, approval and run status.  
**P4 — Universalization:** expand workflow skills only after conformance tests and provider evidence; learn from CER and Living Graph.  
**P5 — Production:** security review, privacy/data agreements, operational monitoring, incident response, support and independently verified end-to-end outcomes.

## 9. Acceptance criteria for this release

- A known workflow produces a deterministic DAG.
- Every dependency references a known task.
- Cycles, duplicate task IDs and unknown dependencies are rejected.
- Risky/external actions are marked for approval.
- Unknown and ambiguous workflows are not fabricated.
- Phrase matching respects word boundaries and accents.
- The same request produces the same plan fingerprint.
- Unit tests run without network access.
- Documentation clearly distinguishes planning from execution and implemented fields from roadmap fields.

## 10. Positioning

**CEUNIA:** intelligence for freeing and evolving human intelligence.  
**Agency:** discovers friction and implements measurable solutions.  
**ONECLICK:** turns an intention into a coordinated, verifiable process.  
**UIOE:** compiles intentions into reusable workflow systems.

The strategic shift is from automating isolated tasks to automating the design and implementation of systems that perform tasks, while preserving human creativity, judgment and meaningful relationships.
