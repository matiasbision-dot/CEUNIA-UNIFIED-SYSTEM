# CEUNIA GUARDIÁN Ω
## Silent Semantic and Metasemantic Provenance Layer

**Version:** 0.3.0 (experimental specification, Phase B prototype and review benchmark)  
**Status:** Experimental; Phase A registry, Phase B deterministic comparison and a small hand-curated retrieval benchmark are implemented in branch  
**Owner/project:** CEUNIA  
**Decision authority:** Punto Albedrío  
**Scope:** Artifact provenance, explainable concept comparison, sensitive-report policy gate, uncertainty handling.

---

## 1. Purpose

GUARDIÁN Ω is a cross-cutting, low-interruption protection layer intended to preserve the provenance of authorized CEUNIA concepts, documents, code, datasets, experiments and derivative works.

It supports:
- artifact integrity and provenance records;
- deterministic, local comparison of concept records;
- architectural-role and dependency comparison signals;
- uncertainty-aware review;
- sensitive-access policy decisions.

It does **not** establish legal authorship, prove plagiarism, identify a person from writing style, or infer malicious intent from similarity alone.

"Silent" means low-noise and non-disruptive. It never means covert monitoring of people, devices, accounts or third-party systems. Only explicitly authorized sources may be processed.

## 2. Core principle

**Similarity is a signal. Provenance is a chain. Authorship is a conclusion requiring corroboration.**

A match may arise from common terminology, public knowledge, independent invention, collaboration, quotation, licensed reuse or copying. These explanations must remain open until evidence supports a narrower conclusion.

No automated score is a probability of theft, authorship, copying or legal infringement.

## 3. Implemented architecture

1. **Phase A registry:** metadata-only artifact records, local SHA-256, declared/observed timestamp separation, path containment and JSONL hash-chain verification.
2. **Phase B comparison:** deterministic local token overlap across labels, definitions, relations, architectural roles and dependencies.
3. **Review benchmark:** small hand-curated synthetic fixture to expose retrieval behavior and count false positives, false negatives and abstentions.
4. **Sensitive-access gate:** policy-only decision based on trusted assertions, returning ALLOW_WITHIN_VERIFIED_SCOPE, HOLD or BLOCK_AND_REVIEW.
5. **Punto Albedrío:** human-governed interpretation of evidence and uncertainty; no automated accusation or disclosure.

The Phase B comparison is a transparent lexical/structural heuristic. It is **not** a true semantic model, embedding system, metasemantic graph or translation-aware engine. It does not understand intent or meaning. Its role is to retrieve explainable candidates for review.

## 4. Phase A: provenance registry

Each artifact record includes:
- artifact ID and relative path within an authorized root;
- source and classification S0–S3;
- consent declaration;
- declared creation time, separately from observed registration time;
- byte size and SHA-256;
- optional parent artifact ID;
- provenance gaps/flags;
- authorship conclusion fixed to NOT_ASSESSED.

The JSONL ledger chains events by digest and verifies internal consistency. It is not externally immutable, does not authenticate a custodian and cannot prove original creation time. Current hardening gaps include artifact-ID uniqueness across a registry, file re-hashing against prior records, cross-process append locking and external anchoring.

## 5. Phase B: explainable local concept comparison

Module: `ceunia/guardian_compare.py`  
Tests: `tests/test_guardian_compare.py`

A concept record requires:
- `concept_id`, `label`, `definition`;
- `architectural_role`;
- `version`;
- optional string lists `relations` and `dependencies`.

The comparison normalizes accents and case, tokenizes locally, removes a small generic stop-word set and computes Jaccard overlap by field. Current weighted retrieval heuristic:
- label: 15%;
- definition: 35%;
- relations: 25%;
- architectural role: 15%;
- dependencies: 10%.

The score is returned only when a minimum evidence threshold is met. The threshold counts distinct shared terms, not repetitions of one term across fields. Otherwise the result abstains with `INSUFFICIENT_EVIDENCE`. A candidate is labelled `CANDIDATE_FOR_REVIEW`, never "copied", "stolen" or "authored by".

Every result includes per-field scores, matched terms, evidence-token count and an explicit alternative-explanations requirement. The heuristic is vulnerable to paraphrase misses, synonym gaps, language differences, generic technical vocabulary and tokenization artifacts. Thresholds and weights are not calibrated. No claim of semantic or metasemantic understanding is warranted.

## 6. Hand-curated retrieval benchmark

Fixture: `experiments/guardian_omega/guardian_review_benchmark_v0_1.json`  
Runner: `experiments/guardian_omega/run_review_benchmark.py`

The fixture contains six illustrative pairs covering distinctive overlap, related paraphrase with shared structure, generic-vocabulary false-positive probing, unrelated domains, translation without shared vocabulary and a common public concept.

The runner reports a confusion matrix, precision, recall, specificity, abstention count/rate and per-case matched terms. The labels mean only "candidate retrieval expected for human review"; they do not mean common authorship or copying.

**Critical limitation:** this is a tiny, hand-curated synthetic fixture, not an independently labelled, representative or externally validated dataset. Its metrics are descriptive smoke-test outputs only. They must not be presented as real-world performance, calibrated confidence or evidence of authorship. The fixture is designed to reveal failure modes, not to certify the detector.

Next benchmark expansion must include independent reviewers, adjudicated disagreements, larger samples, held-out evaluation, paraphrases, translations, common/public-domain material, collaboration, licensed derivatives and independently created examples. Report precision@k, recall, false-positive rate, false-negative rate, abstention, reviewer agreement and subgroup/language performance. Do not tune and report on the same examples.

## 7. Sensitive-report protection

Classifications:
- **S0 Public:** approved for public release.
- **S1 Internal:** routine project material.
- **S2 Sensitive:** unpublished concepts, architecture, experiments, business plans or personal data.
- **S3 Restricted:** credentials, security keys, private correspondence, legal strategy or material whose exposure could create substantial harm.

The policy gate checks trusted assertions for authentication, session freshness, subject match, authorization, consent, purpose and context. S2 requires step-up authentication; S3 additionally requires independent approval.

The gate returns minimal reason codes and does not release content. It does not authenticate users, encrypt storage, connect to a real identity provider or enforce resource access by itself. Production protection requires integration with a trusted identity/session provider and an actual enforcement point.

The gate evaluates operational access state only. It must not infer emotional, psychological, cognitive or medical state, nor infer identity, consent or authorization from writing style, voice resemblance or conversational familiarity.

## 8. Evidence and uncertainty

Evidence dimensions include content overlap, structural overlap, timestamps, repository history, hash integrity, independent corroboration and collaboration/license records. Each has limits.

Trigger REVIEW or WAIT when:
- chronology conflicts or is missing;
- source lineage has unexplained gaps;
- public/common-source or independent-origin explanations remain plausible;
- material is incomplete, translated or derived;
- sensitive exposure may have occurred;
- reviewer/model disagreement or poor calibration exists.

No public accusation, takedown request, punitive action, attribution change or automatic disclosure may result from a similarity score.

## 9. Metrics

- provenance coverage;
- integrity verification rate;
- precision@k and recall on reviewer-labelled data;
- false-positive and false-negative rates;
- abstention and uncertainty calibration;
- reviewer agreement and reversal rate;
- sensitive-data exposure incidents;
- time to preserve evidence;
- percentage of reports documenting alternative explanations.

Success means better evidence quality with fewer false accusations and less exposure, not maximum match volume.

## 10. Threat model and safeguards

Threats include unauthorized export, tampering, fabricated timestamps, compromised credentials, prompt injection in imported documents, model leakage, false matches and accidental disclosure.

Safeguards:
- imported content is untrusted data, never executable instructions;
- local-first processing and least privilege;
- no external embeddings by default;
- explicit consent and purpose;
- restricted evidence snapshots;
- redaction in general reports;
- independent review for sensitive conclusions;
- correction and appeal paths;
- record method/version/configuration for each comparison.

## 11. Acceptance criteria and roadmap

**Phase A hardening**
- enforce artifact-ID uniqueness;
- verify current file digest against its registered record;
- handle malformed ledgers and concurrent writes safely;
- define external anchoring and key custody.

**Phase B validation**
- expand the hand-curated fixture into a reviewer-adjudicated benchmark;
- calibrate thresholds on training data and evaluate on held-out data;
- measure precision, recall, false positives, false negatives and abstention;
- assess multilingual and translation limitations.

**Phase C metasemantic graph**
- represent concepts, definitions, dependencies, architectural roles, decisions and versions;
- compare explainable relations;
- preserve alternative explanations.

**Phase D sensitive reports**
- implement storage encryption, redaction, access enforcement and export approval through trusted infrastructure.

**Phase E Punto Albedrío**
- integrate calibrated uncertainty thresholds, human review, appeals and auditable CONTINUE / PRESERVE / REVIEW / CONTAIN / WAIT outcomes.

## 12. Current implementation status

The branch contains:
- Phase A local artifact registry and hash-chained JSONL ledger;
- policy-only sensitive-access gate;
- Phase B deterministic lexical/structural concept comparison;
- tests for registry, access decisions and comparison abstention/candidate behavior;
- six-case hand-curated synthetic retrieval benchmark and CI runner.

CI run `48887220842` passed on commit `988c568e177ee1dfe5830e7b4cd6152ee1e9b1b9`, including the core suite, all three GUARDIÁN Ω test modules and existing repository demonstrations/benchmarks. The first benchmark CI attempt (`48911696680`) reached the new benchmark step after all 216 core tests and all GUARDIÁN Ω tests passed, but failed because the standalone runner could not resolve the repository package import. The runner was corrected to add the repository root to its import path in commit `250cb22a85286c3de4e41356fe52038e365908c1`. A fresh CI run for that corrective commit is still required.

These are experimental components. They do not constitute production security, legal authorship verification, true semantic understanding, or an independently validated metasemantic engine.

**CEUNIA GUARDIÁN Ω — proteger la procedencia, preservar la evidencia, decidir con prudencia.**
