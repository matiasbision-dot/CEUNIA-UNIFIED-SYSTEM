"""CEUNIA specialist-agent registry v1.

This module assigns logical responsibilities. It does not instantiate model
providers, workers, background processes, or autonomous agents.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re
from typing import Iterable


_ID = re.compile(r"^[A-Z]{2}-\d{2}$")
_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class RuntimeStatus(str, Enum):
    LOGICAL_ONLY = "logical_only"


class AssignmentStatus(str, Enum):
    ASSIGNED = "assigned"
    NEEDS_ROUTING = "needs_routing"


@dataclass(frozen=True)
class AgentProfile:
    agent_id: str
    name: str
    domain: str
    skills: tuple[str, ...]
    runtime_status: RuntimeStatus = RuntimeStatus.LOGICAL_ONLY

    def __post_init__(self) -> None:
        if not _ID.fullmatch(self.agent_id):
            raise ValueError("agent_id_invalid")
        if not self.name.strip() or not self.domain.strip():
            raise ValueError("agent_name_and_domain_required")
        if not self.skills or len(set(self.skills)) != len(self.skills):
            raise ValueError("agent_skills_must_be_nonempty_and_unique")
        if any(not skill or skill != skill.lower() for skill in self.skills):
            raise ValueError("agent_skills_must_be_lowercase_tokens")


@dataclass(frozen=True)
class ChatAssignment:
    chat_slug: str
    title: str
    primary_agent_id: str
    support_agent_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not _SLUG.fullmatch(self.chat_slug):
            raise ValueError("chat_slug_invalid")
        if not self.title.strip():
            raise ValueError("chat_title_required")
        if self.primary_agent_id in self.support_agent_ids:
            raise ValueError("primary_agent_cannot_be_support")
        if len(set(self.support_agent_ids)) != len(self.support_agent_ids):
            raise ValueError("duplicate_support_agents")


@dataclass(frozen=True)
class WorkAssignment:
    task_id: str
    agent_id: str
    required_skill: str
    status: AssignmentStatus


AGENTS: tuple[AgentProfile, ...] = (
    AgentProfile("AG-00", "Orquestador General", "coordination", ("coordination", "routing", "prioritization")),
    AgentProfile("AG-01", "Metaobservador y Auditor", "assurance", ("audit", "evaluation", "risk-review")),
    AgentProfile("AG-02", "Custodio CER y Memoria Viva", "evidence", ("cer", "provenance", "hashing")),
    AgentProfile("AG-03", "Punto Albedrío y Gobernanza", "governance", ("governance", "approval-gates", "decision-review")),
    AgentProfile("AG-10", "Arquitecto Multiagente Ω10K", "multiagent", ("multiagent", "scheduler", "scaling")),
    AgentProfile("AG-11", "Ingeniero INTER-IA", "integration", ("inter-ia", "mcp", "a2a", "routing")),
    AgentProfile("AG-12", "Especialista NVIDIA", "infrastructure", ("nvidia", "nemo", "infrastructure")),
    AgentProfile("AG-13", "Ingeniero Colab y Notebooks", "notebooks", ("colab", "notebooks", "reproducibility")),
    AgentProfile("AG-14", "Ingeniero GitHub y CI-CD", "engineering", ("github", "ci", "code-review")),
    AgentProfile("AG-15", "Arquitecto CER y Anclajes", "evidence", ("ethereum", "cer-anchors", "cryptographic-evidence")),
    AgentProfile("AG-16", "Especialista Privacidad y PostHog", "observability", ("privacy", "posthog", "telemetry")),
    AgentProfile("AG-17", "Product Manager ONECLICK", "product", ("oneclick", "product", "mvp")),
    AgentProfile("AG-18", "Monetización y E-Audit", "commercial", ("monetization", "sales", "e-audit")),
    AgentProfile("AG-19", "Investigador MULTI-SINGULAR", "research", ("multi-singular", "benchmarks", "experimental-design")),
    AgentProfile("AG-20", "Investigador NEOLEX y Segúnia", "language", ("neolex", "lexical-discovery", "etymology")),
    AgentProfile("AG-21", "Arquitecto CODEX y Metacódigo", "metacode", ("codex", "metacode", "typed-relations")),
    AgentProfile("AG-22", "Investigador TRUE MODE y Potercia", "research", ("true-mode", "potercia", "benchmarking")),
    AgentProfile("AG-23", "Investigador Tríada FT24", "research", ("ft24", "fibonacci", "tesla", "einstein")),
    AgentProfile("AG-24", "Arquitecto Memoria Viva y KNAÁ", "memory", ("memory", "knaa", "retention")),
    AgentProfile("AG-25", "Diseñador LIBÉLULA y PA", "governance", ("libelula", "punto-albedrio", "decision-support")),
    AgentProfile("AG-26", "Investigador Neogénesis", "research", ("neogenesis", "coevolution", "human-ai-study")),
    AgentProfile("AG-27", "Arquitecto METALEXICON", "language", ("metalexicon", "metasemantics", "vocabulary")),
    AgentProfile("AG-28", "Autoría y Propiedad Intelectual", "provenance", ("authorship", "intellectual-property", "contribution-tracking")),
    AgentProfile("AG-29", "Alianzas y Ecosistema", "partnerships", ("partnerships", "ecosystem", "platforms")),
    AgentProfile("AG-30", "Diseñador Club Albedrío", "community", ("club-albedrio", "social-experience", "consent")),
    AgentProfile("AG-31", "Investigador Meta-Alchemical", "materials", ("meta-alchemical", "materials", "physical-validation")),
    AgentProfile("AG-32", "Investigación Evolutiva y Longevidad", "research", ("longevity", "evolution", "evidence-mapping")),
    AgentProfile("AG-33", "Agente Editorial y RAE", "editorial", ("rae", "editorial", "institutional-communication")),
)

CHAT_ASSIGNMENTS: tuple[ChatAssignment, ...] = (
    ChatAssignment("estrategia-ia-global", "Estrategia IA Global", "AG-28", ("AG-01", "AG-29")),
    ChatAssignment("mcp-integracion", "MCP e integración de herramientas", "AG-11", ("AG-10", "AG-14")),
    ChatAssignment("inteligencia-argentina", "Potenciar inteligencia argentina", "AG-29", ("AG-18", "AG-33")),
    ChatAssignment("valuacion-monetizacion", "Valuación y monetización CEUNIA", "AG-18", ("AG-17", "AG-28")),
    ChatAssignment("segynia-neolex-rae", "Segúnia, NEOLEX y RAE", "AG-20", ("AG-27", "AG-33")),
    ChatAssignment("meta-alchemical", "Metamaterialización alquímica", "AG-31", ("AG-20", "AG-21")),
    ChatAssignment("afterlights-colab", "Afterlights y notebooks Colab", "AG-13", ("AG-14", "AG-02")),
    ChatAssignment("nvidia-prototipo", "NVIDIA y prototipo de agentes", "AG-12", ("AG-10", "AG-11")),
    ChatAssignment("programa-10k-ft24", "Programa 10.000 agentes y FT24", "AG-10", ("AG-11", "AG-23")),
    ChatAssignment("github-consolidacion", "Optimización y consolidación GitHub", "AG-14", ("AG-01", "AG-02")),
    ChatAssignment("studio-true-mode", "CEUNIA Studio y TRUE MODE", "AG-22", ("AG-14", "AG-15")),
    ChatAssignment("punto-albedrio-libelula", "Punto Albedrío y LIBÉLULA", "AG-25", ("AG-03", "AG-01")),
    ChatAssignment("multi-singular", "MULTI-SINGULAR", "AG-19", ("AG-23", "AG-01")),
    ChatAssignment("ceunia-estado-del-arte", "CEUNIA hoy y estado del arte", "AG-00", ("AG-01", "AG-29")),
    ChatAssignment("club-albedrio", "Club Social Albedrío", "AG-30", ("AG-10", "AG-25")),
    ChatAssignment("longevidad-evolucion", "Longevidad y evolución", "AG-32", ("AG-01", "AG-24")),
    ChatAssignment("materiales-ambar", "Maderas fosilizadas, ámbar y materiales", "AG-31", ("AG-32", "AG-01")),
    ChatAssignment("ceunia-fit", "CEUNIA FIT", "AG-32", ("AG-24", "AG-01")),
)


class AgentRegistry:
    """Deterministic registry for logical roles and known conversation fronts."""

    def __init__(
        self,
        agents: Iterable[AgentProfile] = AGENTS,
        chats: Iterable[ChatAssignment] = CHAT_ASSIGNMENTS,
    ) -> None:
        agent_items = tuple(agents)
        chat_items = tuple(chats)
        self.agents = {agent.agent_id: agent for agent in agent_items}
        self.chats = {chat.chat_slug: chat for chat in chat_items}
        if len(self.agents) != len(agent_items):
            raise ValueError("duplicate_agent_id")
        if len(self.chats) != len(chat_items):
            raise ValueError("duplicate_chat_slug")
        for chat in chat_items:
            for agent_id in (chat.primary_agent_id, *chat.support_agent_ids):
                if agent_id not in self.agents:
                    raise ValueError(f"chat_references_unknown_agent:{agent_id}")

    def assign_chat(self, chat_slug: str) -> ChatAssignment:
        try:
            return self.chats[chat_slug]
        except KeyError as exc:
            raise KeyError("chat_not_in_known_inventory") from exc

    def assign_task(self, task_id: str, required_skill: str) -> WorkAssignment:
        if not task_id.strip() or not required_skill.strip():
            raise ValueError("task_id_and_skill_required")
        candidates = sorted(
            (agent for agent in self.agents.values() if required_skill in agent.skills),
            key=lambda agent: agent.agent_id,
        )
        if not candidates:
            return WorkAssignment(task_id, "AG-00", required_skill, AssignmentStatus.NEEDS_ROUTING)
        return WorkAssignment(task_id, candidates[0].agent_id, required_skill, AssignmentStatus.ASSIGNED)

    def snapshot(self) -> dict[str, object]:
        return {
            "registry_version": "1.0.0",
            "logical_agent_roles": len(self.agents),
            "known_chat_fronts": len(self.chats),
            "deployed_agent_instances": 0,
            "provider_connections": 0,
            "remote_execution_enabled": False,
            "agents": [
                {
                    "agent_id": agent.agent_id,
                    "name": agent.name,
                    "domain": agent.domain,
                    "skills": list(agent.skills),
                    "runtime_status": agent.runtime_status.value,
                }
                for agent in sorted(self.agents.values(), key=lambda item: item.agent_id)
            ],
            "chat_assignments": [
                {
                    "chat_slug": chat.chat_slug,
                    "title": chat.title,
                    "primary_agent_id": chat.primary_agent_id,
                    "support_agent_ids": list(chat.support_agent_ids),
                }
                for chat in sorted(self.chats.values(), key=lambda item: item.chat_slug)
            ],
        }
