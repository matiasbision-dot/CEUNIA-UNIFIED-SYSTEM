"""Consent-aware domain primitives for Club Social Albedrío.

This module is a domain scaffold only. It does not authenticate users, store profiles,
track physical location, connect XR devices, or execute OneClick transactions.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import FrozenSet, Iterable, Optional


class EntityKind(str, Enum):
    HUMAN = "human"
    HUMAN_AVATAR = "human_avatar"
    TECHNOLOGICAL_AGENT = "technological_agent"
    HYBRID_PRESENCE = "hybrid_presence"
    ORGANIZATION = "organization"


class ControlMode(str, Enum):
    HUMAN = "human"
    AGENT = "agent"
    SHARED = "shared"


class PresenceMode(str, Enum):
    PHYSICAL = "physical"
    VIRTUAL = "virtual"
    MIXED = "mixed"


class ConsentScope(str, Enum):
    SPACE_PRESENCE = "space_presence"
    PROFILE_VISIBILITY = "profile_visibility"
    DISCOVERY = "discovery"
    DIRECT_CONTACT = "direct_contact"
    COLLABORATION = "collaboration"
    ONECLICK_WORK_INVITATIONS = "oneclick_work_invitations"
    SHARED_MEMORY = "shared_memory"
    SENSORY_CAPTURE = "sensory_capture"


@dataclass(frozen=True)
class DigitalIdentity:
    entity_id: str
    kind: EntityKind
    display_label: str
    declared_origin: str
    controller_id: Optional[str] = None
    control_mode: Optional[ControlMode] = None
    capabilities: FrozenSet[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        for field_name in ("entity_id", "display_label", "declared_origin"):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} must not be blank")

        if self.kind in {EntityKind.HUMAN_AVATAR, EntityKind.HYBRID_PRESENCE}:
            if not self.controller_id or not self.controller_id.strip():
                raise ValueError("avatar and hybrid presence require a declared controller")
            if self.control_mode not in {ControlMode.HUMAN, ControlMode.SHARED}:
                raise ValueError("human avatar and hybrid presence require human or shared control")

        if self.kind == EntityKind.TECHNOLOGICAL_AGENT:
            if not self.controller_id or not self.controller_id.strip():
                raise ValueError("technological agent requires a responsible controller")
            if self.control_mode not in {ControlMode.AGENT, ControlMode.SHARED}:
                raise ValueError("technological agent requires agent or shared control")


@dataclass(frozen=True)
class Participation:
    entity_id: str
    space_id: str
    presence_mode: PresenceMode
    consents: FrozenSet[ConsentScope] = field(default_factory=frozenset)
    revoked: bool = False

    def __post_init__(self) -> None:
        if not self.entity_id.strip() or not self.space_id.strip():
            raise ValueError("entity_id and space_id must not be blank")

    def permits(self, scope: ConsentScope) -> bool:
        return not self.revoked and scope in self.consents

    def revoke(self, *scopes: ConsentScope) -> "Participation":
        """Return a new participation with selected scopes revoked.

        With no scopes, revoke the entire participation.
        """
        if not scopes:
            return Participation(
                entity_id=self.entity_id,
                space_id=self.space_id,
                presence_mode=self.presence_mode,
                consents=frozenset(),
                revoked=True,
            )
        remaining = self.consents.difference(scopes)
        return Participation(
            entity_id=self.entity_id,
            space_id=self.space_id,
            presence_mode=self.presence_mode,
            consents=frozenset(remaining),
            revoked=self.revoked,
        )


def may_create_oneclick_invitation(participants: Iterable[Participation]) -> bool:
    """Require explicit OneClick invitation consent from every participant.

    This only permits preparing an invitation. It does not accept an offer,
    create a contract, assign work, or authorize payment.
    """
    members = tuple(participants)
    return bool(members) and all(
        member.permits(ConsentScope.ONECLICK_WORK_INVITATIONS)
        for member in members
    )


def may_start_collaboration(participants: Iterable[Participation]) -> bool:
    """Require explicit collaboration consent from every participant."""
    members = tuple(participants)
    return bool(members) and all(
        member.permits(ConsentScope.COLLABORATION) for member in members
    )
