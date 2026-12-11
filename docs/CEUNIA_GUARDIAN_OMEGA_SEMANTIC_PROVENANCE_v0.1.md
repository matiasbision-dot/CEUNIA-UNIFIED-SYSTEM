# CEUNIA GUARDIÁN Ω
## Silent Semantic and Metasemantic Provenance Layer

**Version:** 0.1.0 (design specification)  
**Status:** Experimental specification, not yet implemented  
**Owner/project:** CEUNIA  
**Decision authority:** Punto Albedrío  
**Scope:** Authorship provenance, semantic comparison, sensitive-report protection, uncertainty handling.

---

## 1. Purpose

GUARDIÁN Ω is a cross-cutting, low-interruption protection layer intended to help preserve the provenance of CEUNIA concepts, documents, code, datasets, experiments and derivative works.

It performs passive-by-default comparisons across authorized materials. It looks for:
- semantic and metasemantic correspondence;
- temporal and version-order evidence;
- provenance and custody continuity;
- unusual changes in attribution or source references;
- possible disclosure of sensitive project information;
- uncertainty that makes an authorship conclusion unsafe.

It does **not** establish legal authorship, prove plagiarism, identify a person from writing style, or infer malicious intent from similarity alone.

"Silent" means low-noise and non-disruptive for the user. It does not mean covert monitoring of people, devices, accounts or third-party systems. Monitoring is restricted to sources the project is authorized to process.

## 2. Core principle

**Similarity is a signal. Provenance is a chain. Authorship is a conclusion requiring corroboration.**

A semantic match may arise from common terminology, prior public knowledge, independent invention, collaboration, quotation, licensed reuse or copying. The system must preserve these competing explanations.

No automated score may be presented as a percentage probability that a named person stole an idea.

## 3. Architecture

```mermaid
flowchart TD
  A[Authorized sources] --> B[Local intake and minimization]
  B --> C[Integrity and provenance ledger]
  B --> D[Semantic comparison]
  B --> E[Metasemantic comparison]
  C --> F[Evidence fusion]
  D --> F
  E --> F
  F --> G[Uncertainty and sensitivity gate]
  G --> H{Punto Albedrío}
  H -->|Continue| I[Quiet monitoring]
  H -->|Preserve| J[Evidence snapshot]
  H -->|Review| K[Restricted human review]
  H -->|Contain| L[Access restriction / quarantine]
  J --> M[Signed audit event]
  K --> M
  L --> M
```

### 3.1 Intake and minimization
- Accept only explicitly authorized project repositories, files, exports and records.
- Record source, acquisition time, declared creation time, version and permissions separately.
- Exclude private third-party material unless there is a lawful basis and explicit authorization.
- Prefer local processing; transmit no sensitive source text to external embedding or language services by default.
- Store only the minimum excerpts or derived features required for a review.

### 3.2 Integrity and provenance ledger
For every artifact:
- stable artifact ID;
- original filename and media type;
- byte length;
- SHA-256 digest;
- source and custodian;
- declared and observed timestamps with timezone;
- parent/derivative relationships;
- commit, release or conversation references where available;
- consent and access classification;
- prior digest and version relation.

A digest verifies that a specific byte sequence has not changed relative to a known digest. It does not independently prove who authored it or when it existed.

### 3.3 Semantic comparison
Compare meaning rather than only literal wording:
- concept and proposition similarity;
- relationships between concepts;
- definitions, examples and operational consequences;
- distinctive combinations and dependency structures;
- paraphrase and translation candidates.

Semantic similarity is a retrieval and triage signal, not an authorship verdict.

### 3.4 Metasemantic comparison
Compare the structure around meaning:
- how a concept is defined and bounded;
- its role in the architecture;
- dependencies and causal claims;
- naming history and changes in terminology;
- relation to prior concepts and later implementations;
- distinctive sequences of decisions, constraints and examples;
- whether the same concept has changed meaning over time.

The system should distinguish:
1. shared vocabulary;
2. shared general idea;
3. similar conceptual structure;
4. distinctive expression or implementation;
5. documented derivation or collaboration;
6. unexplained overlap requiring review.

### 3.5 Sensitive-report protection
Reports are classified:
- **S0 Public:** approved for public release.
- **S1 Internal:** routine project material.
- **S2 Sensitive:** unpublished concepts, architecture, experiments, business plans or personal data.
- **S3 Restricted:** credentials, security keys, private correspondence, legal strategy or material whose exposure could create substantial harm.

Controls:
- default-deny access for S2/S3;
- encryption at rest and in transit where supported;
- role-based least privilege;
- no secrets or raw sensitive excerpts in ordinary logs;
- redacted summaries for general dashboards;
- explicit approval before external export or sharing;
- access and export audit events;
- retention and deletion rules;
- incident response that preserves evidence without widening exposure.

GUARDIÁN Ω must never copy sensitive material into a public issue, pull request, chat, telemetry stream or external service without authorization.

## 4. Evidence model

Each candidate match is represented as an evidence bundle, not a single score.

| Dimension | What it can support | What it cannot prove alone |
|---|---|---|
| Content similarity | Related wording or meaning | Priority or copying |
| Metasemantic structure | Similar architecture or conceptual relations | Common source or intent |
| Timestamp metadata | Declared/recorded sequence | Authentic creation date if metadata is alterable |
| Repository history | Recorded commits and versions | Identity of the human author without account corroboration |
| Hash integrity | Byte-level integrity after capture | Authorship or original date |
| Independent corroboration | Separate support for a timeline or contribution | Universal legal conclusion |
| Collaboration/license record | Permission or shared contribution | Scope beyond the record |

### 4.1 Provenance confidence bands

These bands describe **evidence completeness**, not the probability of theft or authorship.

- **P0 — Unknown:** no reliable provenance.
- **P1 — Declared:** author or custodian declaration only.
- **P2 — Artifact:** identifiable artifact with preserved bytes.
- **P3 — Versioned:** coherent version or repository history.
- **P4 — Corroborated:** independent supporting records.
- **P5 — Externally anchored:** verifiable third-party timestamp or equivalent.
- **P6 — Independently reviewed:** documented specialist review with stated limits.

Never average these bands into a single authorship percentage.

## 5. Uncertainty gate and Punto Albedrío

The layer must prefer abstention over false certainty.

Trigger a review when:
- source timestamps conflict;
- the provenance chain has unexplained gaps;
- a similarity match is high but chronology is unknown;
- there are plausible public, collaborative or independent-origin explanations;
- the source is incomplete, translated, compressed or derived;
- a sensitive artifact may have been exposed;
- model outputs disagree or confidence is poorly calibrated.

Decision outcomes:
- **CONTINUE:** retain quiet monitoring; no concern requiring intervention.
- **PRESERVE:** create a restricted, immutable evidence snapshot.
- **REVIEW:** request authorized human review.
- **CONTAIN:** restrict access to an affected artifact or export path, where technically available and authorized.
- **WAIT:** insufficient evidence; request missing provenance.

No public accusation, takedown request, punitive action or attribution change may be generated automatically.

## 6. Reporting protocol

Every report includes:
1. report ID and generation time;
2. scope and authorized sources;
3. artifact IDs and digests;
4. comparison method and version;
5. observed matches, with exact excerpts minimized or redacted;
6. timeline evidence and gaps;
7. alternative explanations;
8. uncertainty and known limitations;
9. sensitivity classification and recipients;
10. Punto Albedrío decision and human reviewer, if any;
11. follow-up actions and retention date.

The report title must use neutral language, e.g. **"Provenance review required"**, never "theft confirmed" based on automated comparison.

## 7. Metrics

Operational metrics:
- provenance coverage (% artifacts with complete source and custody fields);
- integrity verification rate;
- precision@k of candidate retrieval, assessed by authorized reviewers;
- false-positive rate on known independent/common-source examples;
- false-negative rate on controlled paraphrase tests;
- uncertainty calibration and abstention rate;
- sensitive-data exposure incidents;
- time to preserve evidence after a trigger;
- reviewer agreement and appeal/reversal rate;
- percentage of conclusions with documented alternative explanations.

Success is not maximum detection volume. Success is higher evidence quality with low false accusation and low exposure risk.

## 8. Threat model and safeguards

Threats include:
- unauthorized access or export;
- tampering with artifacts or timestamps;
- fabricated or backdated records;
- compromised credentials;
- prompt injection in imported documents;
- embedding/model leakage;
- false similarity matches;
- collusion or mistaken reviewer identity;
- accidental disclosure through logs or dashboards.

Safeguards:
- treat imported content as untrusted data, never executable instructions;
- separate data plane from decision plane;
- use least privilege and explicit consent;
- retain immutable snapshots and chained event digests;
- require independent reviewer identity for sensitive conclusions;
- provide correction and appeal paths;
- test with adversarial and benign-overlap datasets;
- document model/version/configuration used for every comparison.

## 9. MVP implementation plan

**Phase A — Registry and hashes**
- artifact manifest schema;
- local SHA-256 inventory;
- version links and provenance gaps;
- restricted evidence snapshots.

**Phase B — Semantic retrieval**
- local, replaceable embedding interface;
- exact and semantic candidate search;
- no external transmission by default;
- reviewer-labelled evaluation set.

**Phase C — Metasemantic graph**
- concepts, definitions, dependencies, decisions and versions;
- graph comparison with explainable matched relations;
- alternative-explanation checklist.

**Phase D — Sensitive reports**
- S0–S3 classification;
- redacted report renderer;
- access control and audit events;
- export approval gate.

**Phase E — Punto Albedrío integration**
- uncertainty thresholds calibrated on test data;
- CONTINUE / PRESERVE / REVIEW / CONTAIN / WAIT;
- human review and appeal workflow;
- no automatic legal or public accusation.

## 10. Acceptance criteria

The MVP is not ready for production until:
- identical files reproduce the same SHA-256;
- changed files produce a different digest;
- source and declared timestamps remain separate;
- common phrases and public-domain concepts do not produce authorship claims;
- paraphrase tests retrieve candidates without asserting copying;
- uncertain chronology leads to WAIT or REVIEW;
- S2/S3 content is redacted from general logs;
- external export requires explicit authorization;
- every decision is auditable;
- reviewers can record alternative explanations and reverse a preliminary assessment;
- tests demonstrate that the system does not infer identity or intent from writing style.

## 10.1 User-state verification gate for sensitive disclosure

Before any S2 or S3 information is displayed, exported or otherwise disclosed, a dedicated Metaintelligence Verification Gate evaluates the current access context using trusted authentication and authorization services.

Required checks:
- authenticated session and session freshness;
- match between the authenticated subject and the requesting session;
- explicit resource-level authorization;
- recorded consent for the stated purpose;
- consistency between request, resource, purpose and active permissions;
- step-up authentication for S2 and S3;
- independent approval for S3.

Decision outcomes:
- **ALLOW_WITHIN_VERIFIED_SCOPE:** every required check passed; this is permission to proceed only within the verified resource and purpose.
- **HOLD:** required evidence is missing, expired or unverified. Sensitive data remains undisclosed.
- **BLOCK_AND_REVIEW:** identity/session mismatch or contextual contradiction is detected. Sensitive data remains undisclosed and an authorized review is required.

The gate evaluates operational access state, not a person's emotional, psychological, cognitive or medical condition. It must not infer identity, consent, intent or authorization from writing style, conversational familiarity, voice resemblance or a user assertion in an untrusted document.

All assertions must originate from trusted identity, session, consent and policy providers. Chat text alone cannot authorize disclosure. The gate returns minimal reason codes and must not place sensitive content, credentials or secrets in ordinary logs. It does not itself authenticate users, encrypt storage, or release data; it is a policy decision component that must be integrated with an actual access-control enforcement point.

## 11. Current status

This document remains an **experimental specification**. The repository branch now includes a policy-only sensitive-access decision function and tests. It does not authenticate users, enforce storage permissions, encrypt data, or connect to a trusted identity provider. Semantic monitoring, secure storage and production disclosure enforcement are not implemented.

The next implementation step is integration with a trusted identity/session provider and an actual access-control enforcement point, followed by adversarial tests for stale sessions, privilege changes, consent withdrawal and conflicting context.

**CEUNIA GUARDIÁN Ω — proteger la procedencia, preservar la evidencia, decidir con prudencia.**
