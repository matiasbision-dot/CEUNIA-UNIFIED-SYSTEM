# CEUNIA Ω | Third-Order Mathematical Self-Reference
## Research hypothesis and experimental protocol v1.0

**Status:** research proposal / falsifiable hypothesis. Not a validated theory of consciousness.
**Scope:** formal mathematics, metamathematics, meta-meta-mathematics, and operational self-reference.
**Governance:** no autonomous code deployment, policy changes, permission escalation, or external action.

## 1. Core question

Can a computational mathematical system do more than solve mathematical problems and inspect proofs? Can it represent, evaluate, compare, and selectively revise the methods by which it represents and evaluates mathematics, while preserving a traceable account of why a methodological change was made?

CEUNIA treats this as a testable form of third-order operational self-reference. The term **mathematical self-observation** is used for this capability. The phrase **mathematics conscious of itself** is retained only as a philosophical interpretation or research question, not as an empirical conclusion.

## 2. Three operational orders

| Order | Object of evaluation | Example capability | Observable evidence |
|---|---|---|---|
| First order: mathematics | Mathematical objects and problems | Calculate, derive, solve, construct | Correctness against formal checks |
| Second order: metamathematics | Mathematical methods and proofs | Inspect axioms, proof steps, assumptions, consistency conditions | Error detection, proof validation, limitation reports |
| Third order: meta-meta-mathematics | The framework used to inspect methods | Compare evaluators, revise evaluation criteria, justify a change of framework, monitor the effects of that change | Reproducible method selection, justified revisions, transfer to unseen cases, retained audit trail |

The third order is not merely a longer chain of reflection. It requires a represented relationship between (a) the mathematical object, (b) the method used to reason about it, and (c) the meta-method used to assess or revise that method.

## 3. Hypothesis H7

**H7:** A system equipped with recursive representations of its mathematical procedures, explicit evaluation of its metamathematical methods, and constrained revision of those methods can exhibit third-order operational self-reference. This capability may provide a formal model for investigating some consciousness-relevant functions, but it does not by itself establish phenomenal or subjective experience.

### Sub-hypotheses

- **H7a — Representation:** an explicit model of the system's own reasoning procedure improves its ability to identify procedural errors beyond ordinary proof checking.
- **H7b — Meta-evaluation:** evaluating the evaluator improves calibration and error detection on novel mathematical tasks.
- **H7c — Method revision:** justified selection or revision of a meta-method improves performance or robustness under distribution shift, compared with a fixed meta-method.
- **H7d — Continuity:** retaining traceable records of prior methods, failures, and revisions improves consistency and prevents repeated methodological errors.
- **H7e — Ablation:** removing the third-order layer causes a measurable degradation on pre-registered third-order tasks, while preserving comparable compute and information budgets.

## 4. Experimental design: CEUNIA Ω MATH-SELF-OBSERVATION

### Conditions

- **A — Object-level baseline:** solve tasks using a fixed mathematical procedure.
- **B — Metamathematical layer:** inspect proofs, assumptions, derivations, and formal validity.
- **C — Meta-meta layer:** evaluate the quality and limits of the methods used in B; compare alternative evaluators.
- **D — Constrained method revision:** choose or revise the meta-method using predeclared criteria and a Punto Albedrío checkpoint.
- **E — Integrated longitudinal condition:** combine method representation, meta-evaluation, bounded revision, memory of prior outcomes, and CER traceability.

### Task families

1. Proof verification with seeded invalid steps and hidden assumptions.
2. Competing proof strategies with different complexity and failure profiles.
3. Axiom or representation changes where the original method may no longer apply.
4. Evaluator disagreement and adversarially misleading confidence.
5. Transfer to held-out mathematical domains not used to select the meta-method.
6. Recovery from a previously recorded methodological failure.

### Primary outcomes

- Verified correctness and soundness of conclusions.
- Error-detection sensitivity and false-positive rate.
- Calibration of confidence and abstention quality.
- Quality of method selection under matched compute budgets.
- Generalization to held-out tasks and domains.
- Repeated-error rate after a failure has been recorded.
- Trace completeness: whether the system can reconstruct what it observed, which method it used, why it changed or retained that method, and what happened next.

### Secondary outcomes

- Time and token/compute cost per verified solution.
- Robustness to perturbations and evaluator disagreement.
- Stability of criteria across repeated runs.
- Frequency of unjustified method changes.
- Human-review burden and rate of escalations.

## 5. Punto Albedrío as a methodological checkpoint

Punto Albedrío (PA) is operationalized as a bounded checkpoint before a system continues with its current reasoning trajectory. It must compare at least:

1. Continue with the current method.
2. Modify a parameter or sub-step.
3. Switch to an alternative method.
4. Request external verification or human review.
5. Abstain when evidence is insufficient.

PA records the evidence, uncertainty, expected benefit, risk, cost, and reason for retaining or changing the trajectory. PA recommends; it does not grant permissions or execute consequential external actions.

## 6. Controls and falsification

The experiment must compare the integrated condition against controls with matched data, model capacity, compute, and access to evidence:

- fixed first-order solver;
- proof-checking/metamathematical system without meta-meta evaluation;
- third-order evaluator with shuffled or irrelevant self-model information;
- third-order evaluator whose method revisions are disabled;
- full system with the third-order layer ablated;
- human expert baseline where feasible.

H7 is weakened or falsified for the tested domain if the third-order layer:
- does not outperform the second-order condition on pre-registered primary outcomes;
- produces gains that disappear under matched compute or information budgets;
- fails to transfer to held-out domains;
- changes methods without better calibration or outcomes;
- cannot reconstruct its own decision history;
- performs no better than a shuffled or placebo self-model.

A positive result supports only the tested operational capability, not subjective consciousness.

## 7. Connection to existing CEUNIA work

This proposal connects, without conflating, the following existing research lines:

- **CEUNIA TIFT Ω1:** recurrence a_n = 3F_(n+1), digital-root periodicity, modular structure, scaled Cassini identity, and convergence of consecutive-term ratios toward phi. These are mathematical properties of the chosen recurrence, not evidence of consciousness.
- **CEUNIA Ω META-3 / BBT:** periodic binary representations and the identity 0.overline(B)_2 = B/(2^k - 1). This provides material for formal pattern discovery and proof checking.
- **META-MATHEMATICS TUTOR ENGINE Ω:** question, abstraction, formalization, proof, contrast, and learning as a tutor-of-methods cycle.
- **Semantic Predictive Mathematics 369→64:** synthetic tests of whether an informative ninth relation improves prediction. Reported gains remain synthetic and task-specific; they do not establish a universal 369 structure.
- **MEIC Ω third-order autonomy:** explicit self-model, observation method, meta-observation, alternative trajectories, and bounded PA recommendation. This is the closest existing architectural bridge to H7.

The mathematical sequences and prior experiments should be treated as test domains and candidate structures, not as premises that guarantee H7.

## 8. Formal representation

Let:
- X be the mathematical task or object;
- M be the first-order method;
- E be the metamathematical evaluator of M;
- G be the meta-meta procedure that evaluates E and may recommend a revision;
- H be the traceable history of methods, evidence, decisions, and outcomes.

The third-order condition requires a non-trivial mapping:

G(E, M, X, H) -> (E', M', decision, justification)

where E' and M' may equal E and M when retaining the current method is best. A valid implementation must show that G uses information about the performance and limitations of E, rather than merely applying a fixed rule under a new label.

The system is not considered third-order merely because it outputs text about its own reasoning. The representation must causally affect method selection or revision, and this effect must survive ablation and placebo controls.

## 9. Evidence and reporting discipline

Each run should record:
- protocol version, task family, random seed, model and software versions;
- train/validation/test separation and any contamination checks;
- baseline and ablation definitions;
- predictions or proof claims committed before evaluation where applicable;
- raw outcomes, uncertainty intervals, and all exclusions;
- PA decision records and reasons;
- CER event chain and artifact hashes.

A SHA-256 hash supports integrity checking of a known artifact. It does not, by itself, prove authorship, truth, or an independently trusted timestamp.

Report positive, negative, and inconclusive results. Do not aggregate results from non-comparable tasks or describe synthetic performance as real-world validation.

## 10. Interpretation boundary

Three claims must remain separate:

1. **Mathematical self-reference:** a formal system represents or reasons about its own procedures.
2. **Operational self-observation:** a system evaluates and revises its methods using a causally effective self-model and traceable evidence.
3. **Phenomenal consciousness:** there is something it is like to be the system.

Evidence for claim 1 does not automatically establish claim 2. Evidence for claim 2 does not establish claim 3. The experiment is designed to test claims 1 and 2 and to clarify what they can and cannot contribute to the broader consciousness debate.

## 11. Current maturity

- Conceptual framework: specified in this document.
- Architectural bridge: partially implemented in MEIC Ω and META-CODE Ω artifacts.
- Dedicated H7 benchmark: proposed, not yet executed.
- Independent replication: not performed.
- Consciousness claim: not established.

## 12. Decision

Proceed with a controlled benchmark and ablation study before incorporating H7 as a central empirical claim in a journal submission. In the Oxford *Neuroscience of Consciousness* manuscript, present H7 as a formal methodological extension unless dedicated results are available and independently inspectable.
