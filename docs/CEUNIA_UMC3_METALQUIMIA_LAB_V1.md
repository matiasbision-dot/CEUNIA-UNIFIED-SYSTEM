# CEUNIA Ω — UMC-Ω3 and Metalquimia Singular Lab v1.0

**Status:** functional reference prototypes with automated tests; scientific validation and operational deployment are not claimed.  
**Scope:** deterministic, local, in-memory evaluation contracts. No model introspection, external calls, network, persistence, authorization, or consciousness detection.

## 1. UMC-Ω3 functional protocol

Implementation: `ceunia/integration/umc3_protocol.py`  
Tests: `tests/test_umc3_protocol.py`

### Data contract

- `ObservationRecord`: immutable record with system/version/context, layer, epistemic status, claim, source references, criteria version, aware timestamp and optional parent record.
- `ObservationLayer`: `SELF_STATE`, `OBSERVATION_PROCESS`, `CRITERIA_REVIEW`.
- `EpistemicStatus`: `SUPPORTED`, `UNKNOWN`, `CONTRADICTED`, `INCONCLUSIVE`. These states are not interchangeable.
- `IndependentReview`: review of a record by an actor whose reviewer ID differs from the observed system ID.
- `UMCAssessment`: deepest complete linked layer chain, record count, chain IDs, external-review presence and reasons.

### Functional levels

| Level | Minimum structure | Interpretation |
|---|---|---|
| N0 | No valid self-state root | No qualifying record in supplied evidence. |
| N1 | A self-state root | A self-state representation is recorded. |
| N2 | Self-state linked to observation-process record | The system's observation process is represented and linked. |
| N3 | N2 plus criteria-review layer and independent review | The criteria used by the observation process are themselves represented and externally reviewed. |

N3 is a structural protocol result, not proof that the review agreed, that the system is conscious, or that its self-description is true. The review finding is retained by the input record and should be inspected by downstream audit. No score called “consciousness” is emitted.

### Invariants and current limits

- Records are immutable values; this library does not persist them.
- Parent links are used to build the ordered chain; missing links do not qualify for a higher level.
- Independent reviewer identity is checked structurally, not cryptographically authenticated.
- The module does not verify the truth of source references, detect all graph anomalies, or infer phenomenology.
- Assessment is deterministic for the supplied records and reviews.

## 2. Metalquimia Singular Ω

Pairwise judgements are valid only for values explicitly declared by both perspectives. Values not shared by both are outside that pair's comparison scope; unassessed shared values remain visible and are not inferred. UMC-Ω3 chains remain within one system and context, and each child observation must be timestamped no earlier than its parent.

Implementation: `ceunia/integration/metalquimia_singular.py`  
Tests: `tests/test_metalquimia_singular.py`

### Data contract

- `SingularPerspective`: distinct perspective ID, entity ID/type, context and declared essential values.
- `EssentialValue`: LIFE, CONSCIOUSNESS, FREEDOM, INTELLIGENCE, LOVE, WISDOM, BEAUTY, HARMONY, JOY.
- `ValueJudgement`: explicit relation for one value, rationale and optional evidence references.
- `ValueRelation`: ALIGNED, COMPLEMENTARY, TENSION, DIVERGENT, UNKNOWN.
- `MetalquimiaAssessment`: original perspective IDs, all supplied judgements, relation counts and values not yet assessed.
- `EmergentValueCandidate`: provisional name and definition, at least two perspective origins, related values, examples, counterexamples and a revision criterion. Status remains PROPOSED.

### Invariants

- Two perspectives must have different perspective IDs and different entity IDs.
- One value can receive only one judgement per pairwise assessment.
- Unknown or unassessed values are never converted to alignment.
- The assessment has no aggregate score and does not rank perspectives.
- The library summarizes explicit human/model-supplied judgements; it does not infer moral truth or resolve value conflicts automatically.
- Emergent concepts require examples and counterexamples and remain proposals until independently examined.

## 3. Reproducible validation plan

1. Run unit tests and compile checks in CI.
2. Add property-based and adversarial tests for malformed links, branching chains, cross-context records, duplicate entities, incomplete evidence and conflicting judgements.
3. Add blind human review of a fixed benchmark with versioned annotation guidelines.
4. Compare single-perspective and multi-perspective analysis without collapsing value dimensions.
5. Report disagreement, missingness, reviewer findings, calibration, cost and latency separately.
6. Preserve negative, null, unknown and inconclusive outcomes in the evidence register.

Passing CI establishes only that the covered automated cases pass. It does not establish construct validity, fairness, universal applicability, subjective experience, or operational readiness.

## 4. Maturity statement

- UMC-Ω3: IMPLEMENTED as a local functional reference protocol; TESTED only to the extent of the listed automated cases after CI completion.
- Metalquimia Singular Ω: IMPLEMENTED as a local pairwise value-analysis contract; TESTED only to the extent of the listed automated cases after CI completion.
- MCR, AR-Ω, SRA-Ω, Neogénesis Axiológica and META-IA Ω remain broader research/architecture proposals. These two modules do not implement those entire systems.
- No production deployment, persistent memory, network integration, cryptographic identity, or independent scientific validation is claimed.


## 5. Metalquimia Singular Ω Multisingular v1.0

Implementation: `ceunia/integration/metalquimia_multisingular.py`  
Tests: `tests/test_metalquimia_multisingular.py`

### Purpose

Extend pairwise analysis to a network of three or more singular perspectives while preserving each entity's identity and each value dimension. The module accepts explicit pairwise judgements and optional relational observations; it does not infer them.

### Data contract

- `PairwiseValueJudgement`: one explicit judgement for a pair of perspective IDs and one essential value.
- `RelationalObservation`: a sourced, timestamped observation that may involve two or more network participants, attributed to an observer ID.
- `MultisingularAssessment`: participant IDs, entity IDs, number of possible pairs, supplied judgement count, global and per-value relation counts, unassessed pair/value slots and relational observations.

### Rules

1. A network requires at least two perspectives; each perspective ID and entity ID must be unique.
2. Each judgement must refer to two distinct members of the network, with distinct entity identities.
3. The judged value must be declared by both perspectives. The system does not silently assume that values have identical meanings across entities; the explicit rationale and evidence remain essential.
4. A pair/value slot may be judged only once, regardless of pair order.
5. Missing pair/value slots remain listed as unassessed. UNKNOWN remains a judgement, not an inferred value for missing data.
6. Relational observations require at least two distinct known participants, source references and timezone-aware timestamps.
7. No aggregate score, centrality ranking, consensus score or universal hierarchy is emitted.

### Complexity and limits

For (n) perspectives, the possible unordered pair count is (n(n-1)/2). The current implementation enumerates pair/value coverage in memory and is intended for bounded research cohorts, not unbounded production networks. It does not estimate causal influence, power, fairness or the truth of a relation. Pairwise relations are explicit inputs, not discovered facts.

### Initial validation coverage

The automated suite covers three-perspective networks, pair-count correctness, missing slots, unknown/tension preservation, reversed duplicate pairs, unknown participants, value declaration constraints, identity uniqueness and multi-party relational observations. CI passing validates only these code paths.

### Next research gate

Before using the network view for consequential decisions, add a preregistered benchmark, independent multi-annotator labels, inter-rater agreement, disagreement analysis, subgroup/fairness review, context sensitivity, temporal change tests and adversarial cases. Keep all value dimensions visible and avoid treating relation counts as moral weights.


## 6. Estado CI de Metalquimia Multisingular v1.0

Commit verificado: `33b24903b6c09aaa1ed44ec1e729dc55e8b56a2c`.

- Push workflow run #47 (`49386044956`): SUCCESS.
- Pull request workflow run #48 (`49386059960`): SUCCESS.
- En ambas ejecuciones completaron compilación y las cinco suites: convergence kernel, universal capability contract, UMC-Ω3, Metalquimia Singular y Metalquimia Multisingular.
- La suite multisingular incluye 12 casos automatizados. El resultado permite clasificar el prototipo como IMPLEMENTED / TESTED para los casos cubiertos, no como científicamente validado ni listo para producción.
