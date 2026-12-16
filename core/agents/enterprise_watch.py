"""CEUNIA Ω agents for repository convergence and enterprise ecosystem watch.

The core is deterministic and provider-neutral. It plans repository integrations
but never merges or writes to external repositories. Enterprise watchers maintain
company-specific observation schedules and accept evidence from authorized
connectors. A TICE-compatible clock can be injected; UTC is an explicit fallback.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Callable, Iterable, Mapping, Sequence


class AgentAction(str, Enum):
    OBSERVE = "OBSERVE"
    COMPARE = "COMPARE"
    PROPOSE = "PROPOSE"
    WAIT = "WAIT"
    ASK = "ASK"
    ABSTAIN = "ABSTAIN"


class ClockSource(str, Enum):
    TICE = "TICE"
    UTC_FALLBACK = "UTC_FALLBACK"


@dataclass(frozen=True)
class SynchronizedInstant:
    value: datetime
    source: ClockSource
    sequence: int | None = None

    def __post_init__(self) -> None:
        if self.value.tzinfo is None or self.value.utcoffset() is None:
            raise ValueError("clock_must_return_timezone_aware_datetime")


class SynchronizedClock:
    """Adapter boundary for the existing TICE engine.

    Pass a TICE callable returning an aware datetime (or SynchronizedInstant).
    No TICE implementation is fabricated here. Without an injected provider,
    the clock reports UTC_FALLBACK so callers cannot mistake it for TICE sync.
    """
    def __init__(self, tice_now: Callable[[], datetime | SynchronizedInstant] | None = None):
        self._tice_now = tice_now

    def now(self) -> SynchronizedInstant:
        if self._tice_now is None:
            return SynchronizedInstant(datetime.now(timezone.utc), ClockSource.UTC_FALLBACK)
        supplied = self._tice_now()
        if isinstance(supplied, SynchronizedInstant):
            if supplied.source is not ClockSource.TICE:
                raise ValueError("injected_clock_must_identify_as_tice")
            return supplied
        return SynchronizedInstant(supplied, ClockSource.TICE)


@dataclass(frozen=True)
class RepositorySnapshot:
    repository: str
    ref: str
    commit_sha: str
    updated_at: datetime
    tests_status: str = "unknown"
    evidence_level: str = "unverified"


@dataclass(frozen=True)
class FusionProposal:
    target_repository: str
    source_repository: str
    target_ref: str
    source_ref: str
    target_sha: str
    source_sha: str
    action: AgentAction
    reasons: tuple[str, ...]
    requires_human_review: bool = True
    auto_merge_allowed: bool = False


class RepositoryFusionAgent:
    """Creates evidence-based convergence proposals; never performs a merge."""
    def compare(self, target: RepositorySnapshot, source: RepositorySnapshot) -> FusionProposal:
        reasons: list[str] = []
        if target.repository == source.repository and target.ref == source.ref:
            reasons.append("identical_repository_ref")
            action = AgentAction.ABSTAIN
        elif target.commit_sha == source.commit_sha:
            reasons.append("same_commit_no_content_delta")
            action = AgentAction.WAIT
        else:
            if target.evidence_level != "verified" or source.evidence_level != "verified":
                reasons.append("evidence_level_not_verified")
            if target.tests_status != "passed" or source.tests_status != "passed":
                reasons.append("tests_not_confirmed_passed")
            if target.repository != source.repository:
                reasons.append("cross_repository_integration_requires_contract_review")
            reasons.append("compare_diff_and_dependencies_before_pull_request")
            action = AgentAction.PROPOSE
        return FusionProposal(
            target_repository=target.repository, source_repository=source.repository,
            target_ref=target.ref, source_ref=source.ref,
            target_sha=target.commit_sha, source_sha=source.commit_sha,
            action=action, reasons=tuple(reasons),
        )


@dataclass(frozen=True)
class CompanyProfile:
    company_id: str
    display_name: str
    focus: tuple[str, ...]
    official_sources: tuple[str, ...]
    cadence_minutes: int = 360


@dataclass(frozen=True)
class WatchObservation:
    company_id: str
    observed_at: datetime
    clock_source: ClockSource
    topic: str
    summary: str
    source_url: str
    evidence_hash: str
    relevance: float
    action: AgentAction
    next_check_at: datetime


COMPANY_PROFILES: tuple[CompanyProfile, ...] = (
    CompanyProfile("openai", "OpenAI", ("models", "agents", "API", "MCP", "programas para desarrolladores"), ("https://developers.openai.com/", "https://openai.com/news/")),
    CompanyProfile("microsoft", "Microsoft", ("Azure", "Entra", "Graph", "Copilot", "partners"), ("https://learn.microsoft.com/", "https://azure.microsoft.com/updates/")),
    CompanyProfile("google", "Google", ("Gemini", "Vertex AI", "Cloud", "Workspace", "partners"), ("https://ai.google.dev/", "https://cloud.google.com/release-notes")),
    CompanyProfile("anthropic", "Anthropic", ("Claude", "API", "MCP", "agents", "partners"), ("https://docs.anthropic.com/", "https://www.anthropic.com/news")),
    CompanyProfile("nvidia", "NVIDIA", ("NIM", "CUDA", "AI Enterprise", "developer program"), ("https://docs.nvidia.com/", "https://developer.nvidia.com/")),
    CompanyProfile("aws", "Amazon Web Services", ("Bedrock", "compute", "agents", "startup programs"), ("https://docs.aws.amazon.com/", "https://aws.amazon.com/updates/")),
    CompanyProfile("github", "GitHub", ("REST", "GraphQL", "Actions", "Apps", "Copilot"), ("https://docs.github.com/", "https://github.blog/changelog/")),
    CompanyProfile("posthog", "PostHog", ("analytics", "events", "feature flags", "API"), ("https://posthog.com/docs", "https://posthog.com/changelog")),
    CompanyProfile("mercado_pago", "Mercado Pago", ("checkout", "OAuth", "webhooks", "marketplace", "partners"), ("https://www.mercadopago.com/developers/",)),
    CompanyProfile("salesforce", "Salesforce", ("Agentforce", "APIs", "Connected Apps", "partners"), ("https://developer.salesforce.com/docs/",)),
    CompanyProfile("apple", "Apple", ("Apple Developer", "App Intents", "platform APIs", "distribution"), ("https://developer.apple.com/documentation/",)),
    CompanyProfile("deepseek", "DeepSeek", ("models", "API", "coding", "pricing"), ("https://api-docs.deepseek.com/",)),
)


class EnterpriseWatchAgent:
    """One durable, company-specific watcher with an independent cadence."""
    def __init__(self, profile: CompanyProfile, clock: SynchronizedClock):
        self.profile = profile
        self.clock = clock

    def due(self, last_checked_at: datetime | None) -> bool:
        now = self.clock.now().value
        if last_checked_at is None:
            return True
        if last_checked_at.tzinfo is None or last_checked_at.utcoffset() is None:
            raise ValueError("last_checked_at_must_be_timezone_aware")
        return now >= last_checked_at + timedelta(minutes=self.profile.cadence_minutes)

    def record(self, topic: str, summary: str, source_url: str,
               relevance: float) -> WatchObservation:
        if not isinstance(relevance, (int, float)) or isinstance(relevance, bool) or not 0 <= relevance <= 1:
            raise ValueError("relevance_must_be_between_zero_and_one")
        if not topic.strip() or not summary.strip() or not source_url.startswith("https://"):
            raise ValueError("topic_summary_and_https_source_required")
        instant = self.clock.now()
        digest = hashlib.sha256(
            json.dumps([self.profile.company_id, topic, summary, source_url],
                       ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        action = AgentAction.PROPOSE if relevance >= 0.75 else AgentAction.OBSERVE if relevance >= 0.4 else AgentAction.WAIT
        return WatchObservation(
            company_id=self.profile.company_id, observed_at=instant.value,
            clock_source=instant.source, topic=topic, summary=summary,
            source_url=source_url, evidence_hash=digest, relevance=float(relevance),
            action=action,
            next_check_at=instant.value + timedelta(minutes=self.profile.cadence_minutes),
        )


class AgentLedger:
    """Append-only SQLite metadata ledger; source payloads/secrets are not stored."""
    def __init__(self, database_path: str):
        self.path = database_path
        Path(database_path).expanduser().parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS agent_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                event_hash TEXT NOT NULL,
                observed_at TEXT NOT NULL,
                clock_source TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                UNIQUE(agent_id, event_hash)
            )""")
            db.execute("CREATE INDEX IF NOT EXISTS idx_agent_events_time ON agent_events(observed_at)")

    def append(self, agent_id: str, event_type: str, event_hash: str,
               instant: SynchronizedInstant, metadata: Mapping[str, object]) -> bool:
        safe = json.dumps(dict(metadata), ensure_ascii=False, sort_keys=True, default=str)
        with sqlite3.connect(self.path) as db:
            cur = db.execute(
                "INSERT OR IGNORE INTO agent_events "
                "(agent_id,event_type,event_hash,observed_at,clock_source,payload_json) VALUES (?,?,?,?,?,?)",
                (agent_id, event_type, event_hash, instant.value.isoformat(),
                 instant.source.value, safe),
            )
            return cur.rowcount == 1


def build_company_watch_agents(clock: SynchronizedClock | None = None) -> dict[str, EnterpriseWatchAgent]:
    shared_clock = clock or SynchronizedClock()
    return {p.company_id: EnterpriseWatchAgent(p, shared_clock) for p in COMPANY_PROFILES}
