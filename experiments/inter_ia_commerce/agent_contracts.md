# Agent contracts · INTER-IA Commerce Pilot 1.0

## Shared envelope

Every agent receives a task envelope with:
- `operation_id`: stable, non-personal identifier.
- `task_type`: allowed task name.
- `input_ref`: reference to the catalog snapshot / request.
- `source_id` and `source_hash`: provenance.
- `policy_version`: governing policy identifier.
- `deadline`: optional execution deadline.
- `permissions`: explicit capabilities, default deny.

Agents return structured data, never execute external side effects.

## Agent 1: Commercial Assistant

**Purpose:** map a customer query to a catalog SKU and prepare a draft offer.

**Allowed:** search authorized catalog rows; identify missing fields; draft a factual response using source fields.

**Forbidden:** invent availability, alter price, reserve stock, promise delivery, send messages, create orders, infer customer-sensitive traits.

**Output contract:**
- operation_id
- matched_sku (nullable)
- matched_name (nullable)
- price and currency (nullable)
- stock (nullable)
- missing_fields[]
- claims[] with source field references
- status: READY | INCOMPLETE | NOT_FOUND

## Agent 2: Validation Agent

**Purpose:** independently check the proposed response against the same catalog snapshot and policy.

**Allowed:** verify SKU, price, currency, stock, active status, timestamp freshness, and source integrity.

**Forbidden:** repair or overwrite source data; assume the Commercial Assistant is correct; approve external actions.

**Output contract:**
- operation_id
- valid: boolean
- issues[]
- checked_source_hash
- checked_policy_version

## Cross-agent disagreement

Any disagreement about SKU, price, currency, active status, or stock is critical. The result must not be CONTINUE. Missing or stale data must be surfaced, not guessed.

## Metaobserver contract

Observe:
- agent outputs and their source references;
- missing fields and contradictions;
- catalog age and integrity;
- decision and authorization state;
- final measured outcome, when available.

It must not rewrite an agent's output. It emits observations with severity and evidence references.

## Punto Albedrío contract

Input: normalized request, both agent outputs, observer findings, permissions, policy version.

Output:
- decision: CONTINUE | MODIFY | WAIT | STOP
- reasons[]
- alternatives[]
- required_human_action (nullable)
- policy_version

Default deny. Permission to prepare a draft is distinct from permission to send, order, reserve, charge, or modify data. Those latter capabilities are absent from Pilot 1.0.

## Human operator

May review a draft, correct source data in the business's own system, and record an explicit approval. The prototype records authorization state but does not execute the resulting business action.
