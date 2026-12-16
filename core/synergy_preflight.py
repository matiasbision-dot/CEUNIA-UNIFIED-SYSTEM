"""CEUNIA SYNERGY Ω preflight policies.

This module classifies declared project metadata and validates launch plans.
It deliberately does not import project code, spawn processes, access networks,
or invoke MCP tools. It is a policy prototype, not a transport implementation.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import hashlib
import json
import re
from typing import Iterable


class MCPTransport(str, Enum):
    LOCAL_STDIO = "local_stdio"
    HOSTED_HTTP = "hosted_http"


class LaunchDecision(str, Enum):
    INSPECT_ONLY = "inspect_only"
    APPROVAL_REQUIRED = "approval_required"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass(frozen=True)
class MCPServerProfile:
    server_id: str
    transport: MCPTransport
    enabled: bool = False
    endpoint: str | None = None
    command: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", self.server_id):
            raise ValueError("mcp_server_id_invalid")
        if not isinstance(self.transport, MCPTransport):
            raise ValueError("mcp_transport_invalid")
        if not isinstance(self.enabled, bool):
            raise ValueError("mcp_enabled_must_be_boolean")
        if self.transport is MCPTransport.HOSTED_HTTP:
            if not isinstance(self.endpoint, str) or not self.endpoint.startswith("https://"):
                raise ValueError("hosted_mcp_endpoint_must_use_https")
            if self.command:
                raise ValueError("hosted_mcp_must_not_define_local_command")
        elif self.transport is MCPTransport.LOCAL_STDIO:
            if self.endpoint is not None:
                raise ValueError("local_stdio_must_not_define_remote_endpoint")
            if not isinstance(self.command, tuple) or not self.command:
                raise ValueError("local_stdio_command_required")
            if any(not isinstance(part, str) or not part.strip() for part in self.command):
                raise ValueError("local_stdio_command_invalid")


@dataclass(frozen=True)
class ProjectInspection:
    """Untrusted, caller-supplied path metadata. No file or project code is read."""
    marker_paths: tuple[str, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.marker_paths, tuple):
            raise ValueError("marker_paths_must_be_tuple")
        for path in self.marker_paths:
            if not isinstance(path, str) or not path.strip() or path.startswith("/"):
                raise ValueError("marker_path_invalid")
            if ".." in path.split("/"):
                raise ValueError("marker_path_traversal_rejected")


@dataclass(frozen=True)
class LaunchPlan:
    project_type: str
    proposed_commands: tuple[tuple[str, ...], ...]
    plan_sha256: str

    @classmethod
    def build(cls, project_type: str, proposed_commands: Iterable[Iterable[str]]) -> "LaunchPlan":
        if not isinstance(project_type, str) or not project_type.strip():
            raise ValueError("project_type_required")
        commands = tuple(tuple(part for part in command) for command in proposed_commands)
        if any(not command or any(not isinstance(part, str) or not part.strip() for part in command)
               for command in commands):
            raise ValueError("proposed_command_invalid")
        canonical = {"project_type": project_type, "proposed_commands": commands}
        digest = hashlib.sha256(
            json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        return cls(project_type, commands, digest)


def classify_project(inspection: ProjectInspection) -> tuple[str, ...]:
    """Return framework labels from static marker names only; never execute commands."""
    paths = set(inspection.marker_paths)
    found = []
    if "Gemfile" in paths or "config/application.rb" in paths:
        found.append("rails_candidate")
    if "mix.exs" in paths or "config/config.exs" in paths:
        found.append("phoenix_or_elixir_candidate")
    if "package.json" in paths:
        found.append("node_candidate")
    if "pyproject.toml" in paths or "requirements.txt" in paths:
        found.append("python_candidate")
    return tuple(found)


def evaluate_launch(plan: LaunchPlan, *, explicit_user_approval: bool,
                    approved_plan_sha256: str | None = None) -> LaunchDecision:
    """Approval is bound to the exact immutable plan digest."""
    if not isinstance(explicit_user_approval, bool):
        raise ValueError("explicit_user_approval_must_be_boolean")
    if not explicit_user_approval:
        return LaunchDecision.APPROVAL_REQUIRED
    if approved_plan_sha256 != plan.plan_sha256:
        return LaunchDecision.REJECTED
    return LaunchDecision.APPROVED


def server_discovery_candidates(profiles: Iterable[MCPServerProfile]) -> tuple[MCPServerProfile, ...]:
    """List enabled configurations only; this function never connects or spawns."""
    return tuple(profile for profile in profiles if profile.enabled)
