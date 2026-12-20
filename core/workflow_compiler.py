"""Deterministic, offline workflow compiler for CEUNIA / ONECLICK.

This module plans workflows. It never executes external actions or grants
authorization. Unknown intents fail closed and require capability discovery.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import re
import unicodedata


@dataclass(frozen=True)
class TaskSpec:
    task_id: str
    capability: str
    description: str
    depends_on: tuple[str, ...] = ()
    adapter: str = "human_or_local"
    side_effect: str = "none"
    requires_approval: bool = False
    acceptance: str = ""


@dataclass(frozen=True)
class WorkflowPlan:
    status: str
    intent: str
    normalized_intent: str
    tasks: tuple[TaskSpec, ...]
    execution_order: tuple[str, ...]
    acceptance_criteria: tuple[str, ...]
    blockers: tuple[str, ...]
    plan_hash: str


_TEMPLATES: dict[str, tuple[TaskSpec, ...]] = {
    "website": (
        TaskSpec("discover", "requirements", "Define audience, purpose, content and success criteria.", acceptance="A reviewed brief exists."),
        TaskSpec("structure", "information_architecture", "Create sitemap and content structure.", ("discover",), acceptance="Every required page has a defined purpose."),
        TaskSpec("design", "design", "Create a responsive visual direction and page designs.", ("structure",), acceptance="Design review passes."),
        TaskSpec("build", "web_development", "Implement the site using the approved design.", ("design",), adapter="development_environment", acceptance="Build completes."),
        TaskSpec("test", "quality_assurance", "Test links, responsive behavior, accessibility basics and critical flows.", ("build",), adapter="test_runner", acceptance="Required checks pass."),
        TaskSpec("publish", "deployment", "Publish to the approved hosting target.", ("test",), adapter="hosting_provider", side_effect="external_irreversible", requires_approval=True, acceptance="Deployment provider confirms release."),
        TaskSpec("verify", "production_verification", "Verify the public URL and record release evidence.", ("publish",), adapter="http_verifier", acceptance="Public URL returns the expected release."),
    ),
    "commerce_automation": (
        TaskSpec("map_process", "process_discovery", "Map order intake, inventory, fulfillment and customer communication.", acceptance="Process map and baseline are reviewed."),
        TaskSpec("contracts", "data_contracts", "Define systems, fields, ownership and data minimization.", ("map_process",), acceptance="Data contracts are approved."),
        TaskSpec("intake", "order_intake", "Build and validate the order intake workflow.", ("contracts",), adapter="approved_connector", acceptance="Valid and invalid fixtures are handled correctly."),
        TaskSpec("routing", "workflow_routing", "Route orders to the correct operational queue.", ("intake",), adapter="approved_connector", acceptance="Routing tests pass."),
        TaskSpec("notifications", "customer_communication", "Prepare status notifications using approved channels.", ("routing",), adapter="approved_connector", side_effect="external", requires_approval=True, acceptance="Messages are tested and consent rules are enforced."),
        TaskSpec("pilot", "controlled_pilot", "Run a limited pilot with operator supervision.", ("notifications",), adapter="operator_console", side_effect="external", requires_approval=True, acceptance="Pilot results and exceptions are recorded."),
        TaskSpec("measure", "outcome_measurement", "Compare time, cost, errors and customer experience against baseline.", ("pilot",), adapter="analytics", acceptance="A measured pilot report exists."),
    ),
    "software_repository": (
        TaskSpec("requirements", "requirements", "Define repository purpose, scope and acceptance criteria.", acceptance="Requirements are reviewed."),
        TaskSpec("scaffold", "repository_scaffolding", "Create the project structure and development conventions.", ("requirements",), adapter="git_workspace", acceptance="Repository structure is valid."),
        TaskSpec("implement", "software_implementation", "Implement the scoped functionality.", ("scaffold",), adapter="development_environment", acceptance="Implementation is complete."),
        TaskSpec("test", "automated_testing", "Run unit, integration and contract tests.", ("implement",), adapter="test_runner", acceptance="Required tests pass."),
        TaskSpec("review", "code_review", "Review changes, dependencies, security and documentation.", ("test",), adapter="review_system", acceptance="Review findings are resolved or explicitly accepted."),
        TaskSpec("merge", "source_control_merge", "Merge the reviewed changes into the target branch.", ("review",), adapter="git_provider", side_effect="external_irreversible", requires_approval=True, acceptance="Target branch contains the approved commit."),
        TaskSpec("release_verify", "release_verification", "Verify the resulting build or deployment.", ("merge",), adapter="release_monitor", acceptance="Release evidence is recorded."),
    ),
}

_ALIASES = {
    "website": {"website", "web", "pagina web", "sitio web", "landing page"},
    "commerce_automation": {"commerce", "comercio", "automatizar comercio", "automatizacion de comercio", "ventas e inventario"},
    "software_repository": {"repository", "repo", "github", "repositorio", "proyecto de software", "crear app", "crear aplicacion"},
}


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold().strip())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = re.sub(r"[^a-z0-9 ]+", " ", value)
    return re.sub(r"\s+", " ", value)


def _resolve_template(normalized_intent: str) -> str | None:
    padded = f" {normalized_intent} "
    matches = {
        template
        for template, aliases in _ALIASES.items()
        if any(f" {alias} " in padded for alias in aliases)
    }
    # Ambiguous requests require clarification/discovery, never first-match wins.
    return next(iter(matches)) if len(matches) == 1 else None


def _topological_order(tasks: tuple[TaskSpec, ...]) -> tuple[str, ...]:
    by_id = {task.task_id: task for task in tasks}
    if len(by_id) != len(tasks):
        raise ValueError("duplicate_task_id")
    for task in tasks:
        unknown = set(task.depends_on) - set(by_id)
        if unknown:
            raise ValueError("unknown_dependency:" + ",".join(sorted(unknown)))
        if task.task_id in task.depends_on:
            raise ValueError("self_dependency:" + task.task_id)

    remaining = {task.task_id: set(task.depends_on) for task in tasks}
    order: list[str] = []
    while remaining:
        ready = sorted(task_id for task_id, deps in remaining.items() if not deps)
        if not ready:
            raise ValueError("workflow_dependency_cycle")
        for task_id in ready:
            order.append(task_id)
            remaining.pop(task_id)
        for deps in remaining.values():
            deps.difference_update(ready)
    return tuple(order)


def compile_workflow(intent: str) -> WorkflowPlan:
    """Compile a supported intention into an inspectable plan, never execute it."""
    if not isinstance(intent, str) or not intent.strip():
        raise ValueError("intent_required")

    normalized = _normalize(intent)
    selected = _resolve_template(normalized)

    if selected is None:
        payload = {
            "status": "DISCOVERY_REQUIRED",
            "intent": intent.strip(),
            "normalized_intent": normalized,
            "tasks": [],
            "execution_order": [],
            "acceptance_criteria": [],
            "blockers": ["workflow_template_not_found_or_ambiguous", "capability_discovery_required"],
        }
    else:
        tasks = _TEMPLATES[selected]
        order = _topological_order(tasks)
        payload = {
            "status": "PLAN_READY",
            "intent": intent.strip(),
            "normalized_intent": normalized,
            "tasks": [asdict(task) for task in tasks],
            "execution_order": list(order),
            "acceptance_criteria": [task.acceptance for task in tasks],
            "blockers": ["human_approval_required:" + task.task_id
                         for task in tasks if task.requires_approval],
        }

    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return WorkflowPlan(
        status=payload["status"],
        intent=payload["intent"],
        normalized_intent=payload["normalized_intent"],
        tasks=tuple(TaskSpec(**{**row, "depends_on": tuple(row["depends_on"])})
                    for row in payload["tasks"]),
        execution_order=tuple(payload["execution_order"]),
        acceptance_criteria=tuple(payload["acceptance_criteria"]),
        blockers=tuple(payload["blockers"]),
        plan_hash=hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
    )
