"""Offline-first CEUNIA MIDI Omega coupling simulator (no hardware I/O)."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from hashlib import sha256
import json
import time
from typing import Any


class State(str, Enum):
    DISCOVERED = "DISCOVERED"
    IDENTIFIED = "IDENTIFIED"
    AUTHENTICATED = "AUTHENTICATED"
    CAPABILITY_EXCHANGED = "CAPABILITY_EXCHANGED"
    PROBING = "PROBING"
    MUTUAL_REVIEW = "MUTUAL_REVIEW"
    AUTHORIZED = "AUTHORIZED"
    SYNCHRONIZED = "SYNCHRONIZED"
    ACTIVE = "ACTIVE"
    QUARANTINED = "QUARANTINED"
    REJECTED = "REJECTED"
    REVOKED = "REVOKED"
    DISCONNECTED = "DISCONNECTED"


class PA(str, Enum):
    CONTINUE = "CONTINUE"
    PROBE = "PROBE"
    WAIT = "WAIT"
    ADAPT = "ADAPT"
    ISOLATE = "ISOLATE"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    REVOKE = "REVOKE"


@dataclass(frozen=True)
class Capabilities:
    protocols: tuple[str, ...] = ("MIDI1",)
    can_send: tuple[str, ...] = ("NOTE_ON", "NOTE_OFF", "CC")
    can_receive: tuple[str, ...] = ("NOTE_ON", "NOTE_OFF", "CC")
    clock: tuple[str, ...] = ("MIDI_CLOCK",)
    latency_ms: float | None = None
    jitter_ms: float | None = None
    audio: bool = False

    def __post_init__(self) -> None:
        if self.latency_ms is not None and self.latency_ms < 0:
            raise ValueError("latency_ms must be non-negative")
        if self.jitter_ms is not None and self.jitter_ms < 0:
            raise ValueError("jitter_ms must be non-negative")


@dataclass(frozen=True)
class Participant:
    participant_id: str
    capabilities: Capabilities = field(default_factory=Capabilities)
    authenticated: bool = False

    def __post_init__(self) -> None:
        if not self.participant_id.strip():
            raise ValueError("participant_id is required")


@dataclass(frozen=True)
class Affinity:
    rhythmic_fit: float | None = None
    harmonic_fit: float | None = None
    timbre_complementarity: float | None = None
    dynamic_complementarity: float | None = None
    temporal_responsiveness: float | None = None
    mutual_adaptation: float | None = None

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if value is not None and not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1")


@dataclass(frozen=True)
class Event:
    sequence: int
    timestamp_ns: int
    participant_id: str
    action: str
    from_state: str
    to_state: str
    details: dict[str, Any]
    previous_hash: str
    event_hash: str


class EventLedger:
    """In-memory hash chain for reproducible demos; not a signature or identity proof."""

    def __init__(self) -> None:
        self.events: list[Event] = []

    def append(self, participant_id: str, action: str, before: State,
               after: State, details: dict[str, Any] | None = None) -> Event:
        previous = self.events[-1].event_hash if self.events else "0" * 64
        payload = {
            "sequence": len(self.events) + 1,
            "timestamp_ns": time.monotonic_ns(),
            "participant_id": participant_id,
            "action": action,
            "from_state": before.value,
            "to_state": after.value,
            "details": details or {},
            "previous_hash": previous,
        }
        digest = sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        event = Event(**payload, event_hash=digest)
        self.events.append(event)
        return event

    def verify(self) -> bool:
        previous = "0" * 64
        for expected_sequence, event in enumerate(self.events, 1):
            payload = {
                "sequence": event.sequence,
                "timestamp_ns": event.timestamp_ns,
                "participant_id": event.participant_id,
                "action": event.action,
                "from_state": event.from_state,
                "to_state": event.to_state,
                "details": event.details,
                "previous_hash": event.previous_hash,
            }
            digest = sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            if event.sequence != expected_sequence or event.previous_hash != previous or event.event_hash != digest:
                return False
            previous = event.event_hash
        return True


class CouplingSession:
    """Two-party reciprocal admission state machine. Never touches MIDI hardware."""

    def __init__(self, host: Participant, guest: Participant, ledger: EventLedger | None = None) -> None:
        if host.participant_id == guest.participant_id:
            raise ValueError("host and guest must have distinct participant IDs")
        self.host = host
        self.guest = guest
        self.ledger = ledger or EventLedger()
        self.state = State.DISCOVERED
        self.consents = {"host": False, "guest": False}
        self.permissions: frozenset[str] = frozenset()
        self.affinity: Affinity | None = None
        self.pa_recommendation = PA.WAIT
        self._record("DISCOVER", State.DISCOVERED, {"guest": guest.participant_id})

    def _record(self, action: str, target: State, details: dict[str, Any] | None = None) -> None:
        before = self.state
        self.ledger.append(self.guest.participant_id, action, before, target, details)
        self.state = target

    def identify(self) -> None:
        self._require(State.DISCOVERED)
        self._record("IDENTIFY", State.IDENTIFIED)

    def authenticate(self) -> None:
        self._require(State.IDENTIFIED)
        if not (self.host.authenticated and self.guest.authenticated):
            self.pa_recommendation = PA.ISOLATE
            self._record("AUTHENTICATION_FAILED", State.QUARANTINED)
            return
        self._record("AUTHENTICATE", State.AUTHENTICATED)

    def exchange_capabilities(self) -> None:
        self._require(State.AUTHENTICATED)
        common = set(self.host.capabilities.protocols) & set(self.guest.capabilities.protocols)
        if not common:
            self.pa_recommendation = PA.ADAPT
            self._record("NO_COMMON_PROTOCOL", State.QUARANTINED)
            return
        self._record("CAPABILITY_EXCHANGE", State.CAPABILITY_EXCHANGED, {"common_protocols": sorted(common)})

    def probe(self, safe_probe: bool = True) -> None:
        self._require(State.CAPABILITY_EXCHANGED)
        if not safe_probe:
            self.pa_recommendation = PA.ISOLATE
            self._record("UNSAFE_PROBE_BLOCKED", State.QUARANTINED)
            return
        self.pa_recommendation = PA.PROBE
        self._record("ISOLATED_PROBE", State.PROBING, {"safe_probe": True})

    def review(self, host_accepts: bool, guest_accepts: bool, affinity: Affinity | None = None) -> None:
        self._require(State.PROBING)
        self.affinity = affinity
        self.consents = {"host": bool(host_accepts), "guest": bool(guest_accepts)}
        if not all(self.consents.values()):
            self.pa_recommendation = PA.WAIT
            self._record("MUTUAL_CONSENT_NOT_GRANTED", State.REJECTED, {"consents": self.consents})
            return
        self._record("MUTUAL_REVIEW_ACCEPTED", State.MUTUAL_REVIEW, {"consents": self.consents})

    def authorize(self, permissions: set[str], human_approved: bool = False) -> None:
        self._require(State.MUTUAL_REVIEW)
        if not permissions:
            self.pa_recommendation = PA.WAIT
            self._record("EMPTY_PERMISSION_SCOPE", State.REJECTED)
            return
        sensitive = {"TRANSPORT_START", "PROGRAM_CHANGE", "ACTUATOR_CONTROL", "AUDIO_RECORD"}
        if permissions & sensitive and not human_approved:
            self.pa_recommendation = PA.HUMAN_REVIEW
            self._record("HUMAN_APPROVAL_REQUIRED", State.QUARANTINED,
                         {"requested_permissions": sorted(permissions)})
            return
        self.permissions = frozenset(permissions)
        self._record("AUTHORIZE_MINIMUM_SCOPE", State.AUTHORIZED,
                     {"permissions": sorted(self.permissions)})

    def synchronize(self, max_latency_ms: float = 20.0, max_jitter_ms: float = 5.0) -> None:
        self._require(State.AUTHORIZED)
        values = (self.host.capabilities.latency_ms, self.guest.capabilities.latency_ms,
                  self.host.capabilities.jitter_ms, self.guest.capabilities.jitter_ms)
        if any(value is None for value in values):
            self.pa_recommendation = PA.WAIT
            self._record("SYNC_METRICS_MISSING", State.QUARANTINED)
            return
        hlat, glat, hjit, gjit = values
        if max(hlat, glat) > max_latency_ms or max(hjit, gjit) > max_jitter_ms:
            self.pa_recommendation = PA.ADAPT
            self._record("SYNC_BUDGET_EXCEEDED", State.QUARANTINED,
                         {"latency_ms": [hlat, glat], "jitter_ms": [hjit, gjit]})
            return
        self._record("SYNCHRONIZE", State.SYNCHRONIZED,
                     {"max_latency_ms": max_latency_ms, "max_jitter_ms": max_jitter_ms})

    def activate(self) -> None:
        self._require(State.SYNCHRONIZED)
        self._record("ACTIVATE", State.ACTIVE)

    def revoke(self, reason: str = "consent withdrawn") -> None:
        if self.state in {State.REJECTED, State.REVOKED, State.DISCONNECTED}:
            return
        self.permissions = frozenset()
        self._record("REVOKE", State.REVOKED, {"reason": reason})
        self.pa_recommendation = PA.REVOKE

    def disconnect(self) -> None:
        if self.state == State.DISCONNECTED:
            return
        self.permissions = frozenset()
        self._record("DISCONNECT", State.DISCONNECTED)

    def _require(self, expected: State) -> None:
        if self.state != expected:
            raise RuntimeError(f"invalid transition: expected {expected.value}, got {self.state.value}")


def demo() -> dict[str, Any]:
    caps = Capabilities(protocols=("MIDI1", "UMP"), latency_ms=4.2, jitter_ms=0.8)
    host = Participant("host-A", caps, authenticated=True)
    guest = Participant("guest-B", caps, authenticated=True)
    session = CouplingSession(host, guest)
    session.identify()
    session.authenticate()
    session.exchange_capabilities()
    session.probe()
    session.review(True, True, Affinity(0.8, 0.7, 0.9, 0.75, 0.82, 0.88))
    session.authorize({"NOTE_ON", "NOTE_OFF", "CC"})
    session.synchronize()
    session.activate()
    return {
        "state": session.state.value,
        "permissions": sorted(session.permissions),
        "pa_recommendation": session.pa_recommendation.value,
        "events": len(session.ledger.events),
        "cer_chain_valid": session.ledger.verify(),
        "hardware_io": False,
    }


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2, sort_keys=True))
