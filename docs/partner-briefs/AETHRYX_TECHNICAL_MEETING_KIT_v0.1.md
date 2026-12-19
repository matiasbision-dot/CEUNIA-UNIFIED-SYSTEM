# CEUNIA × Aethryx — Technical Meeting Kit

**Prepared for:** Dr. Brindha Jeyaraman, Founder & CEO, Aethryx  
**Prepared by:** Néstor Matías de la Peña, Founder & General Director, CEUNIA  
**Status:** Exploratory proposal; not an endorsed partnership, production integration, or validated commercial product.  
**Version:** 0.1 | 19 December 2026

## 1. Meeting objective

Determine whether a small, safe technical fit assessment is worthwhile between Aethryx runtime governance and CEUNIA's proposed longitudinal workflow-evidence layer.

The meeting is successful if both parties can identify:
1. One workflow where longitudinal evidence may add value.
2. A safe sandbox or offline replay boundary.
3. A minimal event interface and data-minimization approach.
4. A small set of agreed evaluation metrics.
5. Technical owners for a follow-up scoping session.

No exclusivity, IP transfer, commercial commitment, production access, or customer-data access is proposed.

## 2. The complementarity hypothesis

> **Aethryx governs what an AI agent is permitted to do at runtime. CEUNIA explores how the workflow observes, reviews, records and changes over time.**

| Responsibility | Aethryx | Proposed CEUNIA contribution |
|---|---|---|
| Identity, permissions, policies | Authority / enforcement | Consume only approved metadata |
| Runtime approvals and escalation | Authority / enforcement | Record review checkpoint and decision reference |
| Tool execution boundaries | Authority / enforcement | Record proposed action, result reference and outcome |
| Workflow evolution across runs | Existing Aethryx records remain authoritative | CER links versions, observations, decisions and outcomes longitudinally |
| Pre-action reflection | Existing policy and approval controls remain authoritative | Punto Albedrío (PA) proposes a structured review checkpoint |
| Comparative learning | Existing evaluation capabilities remain authoritative | Compare baseline and revised runs using agreed metrics |

CEUNIA must not bypass, weaken, or duplicate Aethryx enforcement. The designated human and Aethryx controls retain action authority.

## 3. Synthetic walkthrough: invoice preparation assistant

**Illustrative only.** No real invoice, customer, vendor, payment, or Aethryx environment is used. No payment is executed.

1. **Request and context:** An enterprise agent is asked to prepare a synthetic invoice for payment. Record workflow version, context version and run ID.
2. **Runtime governance:** Aethryx remains responsible for identity, permissions, policy checks, tool limits, approval gates and execution controls.
3. **Proposed action:** The agent proposes a payment-preparation action. The workflow identifies supporting evidence and any uncertainty or inconsistency.
4. **Punto Albedrío:** Before a consequential step, the workflow records one of five dispositions: proceed under existing authorization, revise, wait, request human review, or abstain. This is a review record, not permission to execute.
5. **Human / runtime decision:** The designated human and Aethryx controls determine whether an action is authorized. The demo never triggers an actual payment.
6. **CER record:** Record the event metadata and references needed to reconstruct the workflow state and outcome without copying sensitive payloads.
7. **Repeat and compare:** Run equivalent synthetic cases against a baseline and a revised workflow. Report positive, neutral and negative results.

## 4. Proposed minimal CER event

The following is a schema sketch, not a deployed interface or finalized contract:

```json
{
  "cer_version": "0.1",
  "run_id": "synthetic-run-001",
  "event_id": "event-001",
  "timestamp_utc": "2026-12-19T00:00:00Z",
  "workflow_id": "synthetic-invoice-assistant",
  "workflow_version": "baseline-1",
  "context_version": "ctx-1",
  "observation_ref": "evidence://synthetic/observation-001",
  "proposed_action": {
    "tool": "payment.prepare",
    "action_class": "consequential",
    "payload_ref": "vault://synthetic/payload-001"
  },
  "review_checkpoint": {
    "type": "punto_albedrio",
    "disposition": "request_human_review",
    "reason_codes": ["vendor_mismatch"],
    "human_decision_ref": null
  },
  "runtime_governance": {
    "provider": "Aethryx-or-placeholder",
    "policy_decision_ref": "policy-event-placeholder",
    "execution_authorized": false
  },
  "outcome": {
    "status": "held_for_review",
    "result_ref": null
  },
  "metrics": {
    "task_quality": null,
    "latency_ms": null,
    "tool_cost": null,
    "evidence_completeness": null
  },
  "integrity": {
    "hash_algorithm": "SHA-256",
    "record_hash": "PLACEHOLDER_NOT_A_REAL_HASH"
  }
}
```

**Data minimization:** reference sensitive payloads rather than copying them into CER. Any real interface requires joint security, privacy, retention and access-control review. Placeholder fields and hashes above are not evidence of an actual execution.

## 5. Pilot proposal

### Scope
- One representative workflow.
- Synthetic or public non-sensitive data only.
- Sandbox or offline replay.
- No production credentials, customer data, or consequential live actions.
- Illustrative starting set: 20–30 synthetic cases, finalized jointly.
- Baseline compared with one revised workflow configuration.

### Roles
**Aethryx**
- Define the sandbox and governance boundary.
- Retain authority over identity, policy, permissions, approvals and execution.
- Identify safe metadata / export interface options.
- Review security and integration feasibility.

**CEUNIA**
- Propose minimal CER schema and PA checkpoint.
- Capture workflow versions, review decisions and outcome references.
- Define measurement protocol before testing.
- Produce a reproducible comparison report, including limitations and negative findings.

**Joint**
- Agree use case, test cases, baseline, metrics, data minimization and stop conditions.
- Review results and decide whether another experiment is justified.

### Measures
| Dimension | Candidate measure |
|---|---|
| Task quality | Completion rate / rubric score |
| Governance | Policy violations blocked; unauthorized tool attempts |
| Reliability | Error rate; recovery success |
| Human oversight | Review rate; usefulness; override rate |
| Efficiency | End-to-end latency; model and tool cost |
| Evidence | Required CER fields present; traceability; reproducibility |

No improvement target is asserted in advance. The goal is a reliable comparison, not a predetermined positive result.

### Deliverables
1. Agreed workflow and data-flow diagram.
2. Minimal CER schema and synthetic example records.
3. Baseline-versus-revised results.
4. Security, privacy and integration boundary notes.
5. Go / no-go recommendation.

## 6. Suggested 30-minute agenda

| Time | Topic |
|---|---|
| 0–5 min | Aethryx priorities and current architecture |
| 5–12 min | CEUNIA complementarity hypothesis |
| 12–20 min | Synthetic workflow and CER walkthrough |
| 20–27 min | Technical fit, interfaces, security and metrics |
| 27–30 min | Decide whether to scope a bounded pilot and name technical owners |

## 7. Questions for Brindha

1. Is longitudinal workflow evidence a meaningful gap alongside Aethryx's current governance and agent mesh?
2. Which single workflow would make the best low-risk test?
3. Which event metadata or interface could be shared safely?
4. Where could CER sit: event stream, export, API callback, or post-run evaluation?
5. Who should join a follow-up technical scoping session?
6. What result would make the experiment worth continuing?

## 8. Opening statement (spoken)

“Thank you for making time, Brindha. I see a possible complementarity rather than a replacement: Aethryx governs runtime permissions, policies and execution boundaries. CEUNIA is exploring whether a longitudinal evidence layer can connect workflow versions, pre-action review points and outcomes across repeated runs. I would like to test that hypothesis with one synthetic workflow, preserve Aethryx as the authority for governance and execution, and agree on measurable criteria before claiming any benefit.”

## 9. Closing statement (spoken)

“If the boundary looks useful, the next step could be a short technical scoping session with the relevant engineers. We can agree one workflow, safe metadata, a baseline, and a small set of metrics. If the evidence does not show added value, we record that and stop. There is no need to make a larger commitment before that.”

## 10. Claims discipline

- Do not claim CEUNIA is a production-ready governance platform.
- Do not claim a live Aethryx integration exists.
- Do not claim independent validation or customer deployments unless documentary evidence is available.
- Present CER and PA as proposed architecture / prototypes.
- Distinguish observed measurements from hypotheses and illustrative examples.
- Never present placeholder data, event IDs or hashes as real experimental evidence.

## 11. Public references

- Aethryx: https://aethryx.ai/
- CEUNIA website: https://seunia.ai/
- CEUNIA repository: https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM
