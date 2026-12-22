"""Integrated CEUNIA runtime: validation, routing, comparison, PA and audit.

Routing is advisory: this module does not invoke models or external providers.
No order, payment, credential, or other consequential action is executed.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import threading
import uuid
from typing import Any, Iterable, Mapping

from core.adapters import ProviderAdapter
from core.evolution import CEUNIAEvolution
from core.meta_observer import CEUNIAMetaObserver
from core.orchestrator import Decision, compare_providers
from core.router import CEUNIARouter
from core.validator import CEUNIAValidator


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


@dataclass(frozen=True)
class RuntimeResult:
    trace_id: str
    status: str
    reason: str
    pa_recommendation: str
    ranked: tuple[dict[str, Any], ...]
    evolution_recommendation: str
    execution_performed: bool
    final_event_hash: str
    validation_status: str
    routing_status: str
    selected_model: str | None


class CEUNIALedger:
    """Append-only SQLite event ledger with a verifiable SHA-256 hash chain."""

    def __init__(self, database_path: str | Path = ":memory:"):
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._db = sqlite3.connect(self.database_path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.execute(
            """CREATE TABLE IF NOT EXISTS runtime_events (
                sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL UNIQUE,
                trace_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                occurred_at TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                previous_hash TEXT NOT NULL,
                event_hash TEXT NOT NULL UNIQUE
            )"""
        )
        self._db.execute(
            "CREATE INDEX IF NOT EXISTS idx_runtime_trace ON runtime_events(trace_id, sequence)"
        )
        self._db.commit()

    @staticmethod
    def _hash(envelope: dict[str, Any]) -> str:
        return hashlib.sha256(_canonical(envelope).encode("utf-8")).hexdigest()

    def append_many(self, *, trace_id: str, events: Iterable[tuple[str, dict[str, Any]]],
                    occurred_at: datetime) -> str:
        if occurred_at.tzinfo is None or occurred_at.utcoffset() is None:
            raise ValueError("occurred_at_must_be_timezone_aware")
        timestamp = occurred_at.astimezone(timezone.utc).isoformat()
        with self._lock:
            try:
                self._db.execute("BEGIN IMMEDIATE")
                row = self._db.execute(
                    "SELECT event_hash FROM runtime_events ORDER BY sequence DESC LIMIT 1"
                ).fetchone()
                previous_hash = row["event_hash"] if row else "0" * 64
                for event_type, payload in events:
                    if not event_type.strip() or not isinstance(payload, dict):
                        raise ValueError("invalid_event")
                    event_id = str(uuid.uuid4())
                    envelope = {
                        "event_id": event_id, "trace_id": trace_id,
                        "event_type": event_type, "occurred_at": timestamp,
                        "payload": payload, "previous_hash": previous_hash,
                    }
                    event_hash = self._hash(envelope)
                    self._db.execute(
                        """INSERT INTO runtime_events
                        (event_id, trace_id, event_type, occurred_at, payload_json,
                         previous_hash, event_hash)
                        VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (event_id, trace_id, event_type, timestamp,
                         _canonical(payload), previous_hash, event_hash),
                    )
                    previous_hash = event_hash
                self._db.commit()
                return previous_hash
            except Exception:
                self._db.rollback()
                raise

    def verify_chain(self) -> dict[str, Any]:
        with self._lock:
            rows = self._db.execute(
                "SELECT * FROM runtime_events ORDER BY sequence"
            ).fetchall()
        previous_hash = "0" * 64
        for expected_sequence, row in enumerate(rows, start=1):
            if row["sequence"] != expected_sequence:
                return {"valid": False, "checked_events": expected_sequence - 1,
                        "reason": "sequence_gap"}
            envelope = {
                "event_id": row["event_id"], "trace_id": row["trace_id"],
                "event_type": row["event_type"], "occurred_at": row["occurred_at"],
                "payload": json.loads(row["payload_json"]),
                "previous_hash": previous_hash,
            }
            if row["previous_hash"] != previous_hash:
                return {"valid": False, "checked_events": expected_sequence - 1,
                        "reason": "previous_hash_mismatch"}
            if self._hash(envelope) != row["event_hash"]:
                return {"valid": False, "checked_events": expected_sequence - 1,
                        "reason": "event_hash_mismatch"}
            previous_hash = row["event_hash"]
        return {"valid": True, "checked_events": len(rows), "final_hash": previous_hash}

    def trace(self, trace_id: str) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._db.execute(
                "SELECT * FROM runtime_events WHERE trace_id=? ORDER BY sequence",
                (trace_id,),
            ).fetchall()
        return [{
            "sequence": row["sequence"], "event_id": row["event_id"],
            "trace_id": row["trace_id"], "event_type": row["event_type"],
            "occurred_at": row["occurred_at"],
            "payload": json.loads(row["payload_json"]),
            "previous_hash": row["previous_hash"], "event_hash": row["event_hash"],
        } for row in rows]

    def close(self) -> None:
        with self._lock:
            self._db.close()


class CEUNIAEngine:
    """One integrated path with explicit validation, routing and execution boundaries."""

    def __init__(self, ledger: CEUNIALedger | None = None, *,
                 router: CEUNIARouter | None = None,
                 validator: CEUNIAValidator | None = None):
        self.ledger = ledger or CEUNIALedger()
        self.router = router or CEUNIARouter()
        self.validator = validator or CEUNIAValidator()
        self.meta_observer = CEUNIAMetaObserver()
        self.evolution = CEUNIAEvolution()

    def evaluate(self, *, intent: str, region: str,
                 adapters: list[ProviderAdapter],
                 price_weight: float = 0.5,
                 time_weight: float = 0.5,
                 occurred_at: datetime | None = None,
                 task_type: str = "general",
                 available_models: Mapping[str, bool] | None = None,
                 preferred_models: tuple[str, ...] = (),
                 excluded_models: tuple[str, ...] = (),
                 require_model_route: bool = False) -> RuntimeResult:
        if not isinstance(adapters, list):
            raise ValueError("adapters_must_be_a_list")
        if not isinstance(require_model_route, bool):
            raise ValueError("require_model_route_must_be_boolean")
        timestamp = occurred_at or datetime.now(timezone.utc)
        if timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise ValueError("occurred_at_must_be_timezone_aware")
        trace_id = str(uuid.uuid4())

        validation = self.validator.evaluate(
            {"intent": intent, "region": region},
            expected_type=dict,
            required_fields=("intent", "region"),
        )
        if validation["valid"]:
            validation_status = validation["status"]
            if not isinstance(intent, str) or not isinstance(region, str):
                validation = self.validator.evaluate(
                    {"intent": str(intent) if intent is not None else "",
                     "region": str(region) if region is not None else ""},
                    required_fields=("intent", "region"),
                )
                validation_status = "rejected"
        else:
            validation_status = validation["status"]

        selected_model = None
        routing_status = "NOT_REQUESTED"
        routing_reason = "no_model_availability_snapshot_supplied"
        if available_models is not None:
            if not isinstance(available_models, Mapping):
                raise ValueError("available_models_must_be_a_mapping")
            route = self.router.route(
                task_type, available=available_models,
                preferred=preferred_models, exclude=excluded_models,
            )
            selected_model = route["selected_model"]
            routing_status = route["status"]
            routing_reason = route["reason"]

        if not validation["valid"]:
            decision = Decision("ABSTAIN", "input_validation_failed", ())
        elif require_model_route and selected_model is None:
            decision = Decision("ABSTAIN", "required_model_route_unavailable", ())
        else:
            if not isinstance(intent, str) or not intent.strip():
                decision = Decision("ABSTAIN", "intent_required", ())
            elif not isinstance(region, str) or not region.strip():
                decision = Decision("ABSTAIN", "region_required", ())
            else:
                decision = compare_providers(
                    intent, region, adapters,
                    price_weight=price_weight, time_weight=time_weight,
                )

        ranked = tuple({
            "provider": item.offer.provider, "price": item.offer.price,
            "currency": item.offer.currency, "minutes": item.offer.minutes,
            "score": item.score,
        } for item in decision.ranked)

        if decision.status == "READY_FOR_USER_CONFIRMATION":
            pa_recommendation, trend = "RECONSIDER_AND_REQUEST_HUMAN_CONFIRMATION", "stable"
        elif decision.status == "CONSULT":
            pa_recommendation, trend = "CONSULT_BEFORE_CONTINUING", "moderate"
        else:
            pa_recommendation, trend = "ABSTAIN", "unstable"

        observation_state = {
            "trace_id": trace_id, "validation_status": validation_status,
            "validation_score": validation["score"], "routing_status": routing_status,
            "selected_model": selected_model, "decision_status": decision.status,
            "reason": decision.reason, "ranked_count": len(ranked),
        }
        observation = self.meta_observer.observe(observation_state)
        evolution = self.evolution.evaluate({
            "trend": trend, "observation": observation, "decision": decision.status,
        })

        events = [
            ("runtime.request_received", {
                "intent_present": isinstance(intent, str) and bool(intent.strip()),
                "region": region if isinstance(region, str) else None,
                "adapter_count": len(adapters),
            }),
            ("runtime.input_validated", validation),
            ("runtime.model_routed", {
                "status": routing_status, "reason": routing_reason,
                "selected_model": selected_model,
                "model_invocation_performed": False,
            }),
            ("runtime.providers_compared", {
                "status": decision.status, "reason": decision.reason,
                "ranked_count": len(ranked), "ranked": list(ranked),
            }),
            ("runtime.meta_observed", observation_state),
            ("runtime.point_albedrio_recommendation", {
                "recommendation": pa_recommendation,
                "execution_performed": False, "authorization_granted": False,
            }),
            ("runtime.evolution_review", {
                "trend": trend, "recommendation": evolution["recommendation"],
                "automatic_policy_change": False,
            }),
        ]
        final_hash = self.ledger.append_many(
            trace_id=trace_id, events=events, occurred_at=timestamp
        )
        return RuntimeResult(
            trace_id=trace_id, status=decision.status, reason=decision.reason,
            pa_recommendation=pa_recommendation, ranked=ranked,
            evolution_recommendation=evolution["recommendation"],
            execution_performed=False, final_event_hash=final_hash,
            validation_status=validation_status, routing_status=routing_status,
            selected_model=selected_model,
        )
