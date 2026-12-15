"""Integrated, privacy-minimizing CEUNIA local runtime.

This runtime coordinates intake, observation, Punto Albedrío and durable
metadata memory. It deliberately does not claim to call an LLM or an external
provider. Raw task text is passed to an optional local handler but is never
persisted by the runtime; only a SHA-256 fingerprint and metadata are stored.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from typing import Callable

from ceunia.affectia import (
    AffectiveAssessment,
    OperationalSignals,
    Recommendation,
    evaluate_affective_state,
    reflect_on_assessment,
)

MAX_TASK_CHARS = 4000
DUPLICATE_WINDOW_SECONDS = 30
ALLOWED_TASK_TYPES = {"general", "analysis", "writing", "code", "decision"}


@dataclass(frozen=True)
class RuntimeDecision:
    action: str
    reason: str


@dataclass(frozen=True)
class RuntimeResult:
    event_id: int | None
    status: str
    route: str
    task_type: str
    decision: RuntimeDecision
    output: dict
    observation: dict
    meta_observation: dict


class CEUNIAEngine:
    """Single-node CEUNIA runtime with a durable SQLite evidence ledger."""

    def __init__(self, database_path: str | None = None,
                 duplicate_window_seconds: int = DUPLICATE_WINDOW_SECONDS):
        if (isinstance(duplicate_window_seconds, bool) or
                not isinstance(duplicate_window_seconds, int) or
                duplicate_window_seconds < 0):
            raise ValueError("invalid_duplicate_window")
        self.database_path = database_path or os.getenv(
            "CEUNIA_RUNTIME_DB", "data/ceunia_runtime.sqlite3"
        )
        self.duplicate_window_seconds = duplicate_window_seconds
        self._handlers: dict[str, Callable[[str, str], dict]] = {}
        self._initialize()

    @contextmanager
    def _connect(self):
        if self.database_path == ":memory:":
            raise ValueError("use_a_file_path_for_persistent_runtime_storage")
        Path(self.database_path).expanduser().parent.mkdir(
            parents=True, exist_ok=True
        )
        db = sqlite3.connect(self.database_path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA busy_timeout=10000")
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def _initialize(self):
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS runtime_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fingerprint TEXT NOT NULL,
                    task_type TEXT NOT NULL,
                    route TEXT NOT NULL,
                    status TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            db.execute(
                "CREATE INDEX IF NOT EXISTS idx_runtime_fingerprint_time "
                "ON runtime_events(fingerprint, created_at)"
            )
            db.execute(
                "CREATE INDEX IF NOT EXISTS idx_runtime_created_at "
                "ON runtime_events(created_at)"
            )

            db.execute("""
                CREATE TABLE IF NOT EXISTS affective_observations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    observed_at TEXT NOT NULL,
                    positive_index REAL NOT NULL,
                    strain_index REAL NOT NULL DEFAULT 0.0,
                    strain_observed INTEGER NOT NULL DEFAULT 0,
                    confidence_index REAL NOT NULL,
                    labels_json TEXT NOT NULL,
                    recommendation TEXT NOT NULL,
                    reasons_json TEXT NOT NULL,
                    trend TEXT NOT NULL,
                    reflection_json TEXT NOT NULL
                )
            """)
            db.execute(
                "CREATE INDEX IF NOT EXISTS idx_affective_source_time "
                "ON affective_observations(source, observed_at)"
            )
            affective_columns = {
                row["name"] for row in db.execute(
                    "PRAGMA table_info(affective_observations)"
                ).fetchall()
            }
            if "strain_observed" not in affective_columns:
                db.execute(
                    "ALTER TABLE affective_observations "
                    "ADD COLUMN strain_observed INTEGER NOT NULL DEFAULT 0"
                )

    @staticmethod
    def fingerprint(task: str) -> str:
        return hashlib.sha256(task.strip().encode("utf-8")).hexdigest()

    @staticmethod
    def classify(task: str, requested_type: str | None = None) -> str:
        if requested_type is not None:
            if not isinstance(requested_type, str):
                return "general"
            normalized = requested_type.strip().casefold()
            return normalized if normalized in ALLOWED_TASK_TYPES else "general"
        lowered = task.casefold()
        if any(token in lowered for token in ("python", "código", "codigo", "program", "bug", "script")):
            return "code"
        if any(token in lowered for token in ("decidir", "decisión", "decision", "conviene", "alternativas")):
            return "decision"
        if any(token in lowered for token in ("analiz", "investig", "compar", "evalu")):
            return "analysis"
        if any(token in lowered for token in ("redact", "escrib", "texto", "documento", "email")):
            return "writing"
        return "general"

    def register_handler(self, task_type: str,
                         handler: Callable[[str, str], dict]) -> None:
        """Register a trusted local, deterministic, side-effect-free handler."""
        if task_type not in ALLOWED_TASK_TYPES:
            raise ValueError("unsupported_task_type")
        if not callable(handler):
            raise ValueError("handler_must_be_callable")
        self._handlers[task_type] = handler

    def _reserve_event(self, *, fingerprint: str, task_type: str,
                       now: datetime) -> tuple[int, bool]:
        cutoff = (now - timedelta(seconds=self.duplicate_window_seconds)).isoformat()
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            duplicate = None
            if self.duplicate_window_seconds > 0:
                duplicate = db.execute(
                    "SELECT 1 FROM runtime_events WHERE fingerprint=? "
                    "AND created_at>=? ORDER BY id DESC LIMIT 1",
                    (fingerprint, cutoff),
                ).fetchone()
            if duplicate:
                cursor = db.execute(
                    """INSERT INTO runtime_events
                    (fingerprint, task_type, route, status, decision, reason, created_at)
                    VALUES (?, ?, 'local_intake', 'CONSERVED', 'CONSERVE',
                            'recent_duplicate_request', ?)""",
                    (fingerprint, task_type, now.isoformat()),
                )
                return int(cursor.lastrowid), True
            cursor = db.execute(
                """INSERT INTO runtime_events
                (fingerprint, task_type, route, status, decision, reason, created_at)
                VALUES (?, ?, 'local_intake', 'PROCESSING', 'PROCESS',
                        'request_reserved_for_local_handler', ?)""",
                (fingerprint, task_type, now.isoformat()),
            )
            return int(cursor.lastrowid), False

    def _finalize_event(self, event_id: int, status: str,
                        decision: RuntimeDecision) -> None:
        with self._connect() as db:
            cursor = db.execute(
                """UPDATE runtime_events SET status=?, decision=?, reason=?
                WHERE id=? AND status='PROCESSING'""",
                (status, decision.action, decision.reason, event_id),
            )
            if cursor.rowcount != 1:
                raise RuntimeError("runtime_event_reservation_lost")

    def _meta_observe(self, limit: int = 20) -> dict:
        with self._connect() as db:
            rows = db.execute(
                "SELECT fingerprint, status, decision FROM runtime_events "
                "ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        if not rows:
            return {"sample_size": 0, "repeat_rate": 0.0,
                    "hold_rate": 0.0, "recommendation": "collect_initial_observations"}
        fingerprints = [row["fingerprint"] for row in rows]
        unique_rate = len(set(fingerprints)) / len(fingerprints)
        hold_rate = sum(row["decision"] in {"HOLD", "CONSERVE"}
                        for row in rows) / len(rows)
        repeat_rate = 1.0 - unique_rate
        if hold_rate > 0.5:
            recommendation = "review_hold_reasons"
        elif repeat_rate > 0.4:
            recommendation = "review_repeated_intents"
        else:
            recommendation = "maintain_and_continue_observing"
        return {
            "sample_size": len(rows),
            "repeat_rate": round(repeat_rate, 4),
            "hold_rate": round(hold_rate, 4),
            "recommendation": recommendation,
            "scope": "recent_runtime_events_only",
        }

    def run(self, task: str, task_type: str | None = None) -> RuntimeResult:
        now = datetime.now(timezone.utc)
        if not isinstance(task, str) or not task.strip():
            decision = RuntimeDecision("HOLD", "empty_or_non_text_input")
            return RuntimeResult(
                None, "HELD", "none", "general", decision,
                {"message": "Se necesita una solicitud de texto."},
                {"input_accepted": False}, self._meta_observe()
            )
        if len(task) > MAX_TASK_CHARS:
            decision = RuntimeDecision("HOLD", "input_exceeds_size_limit")
            return RuntimeResult(
                None, "HELD", "none", "general", decision,
                {"message": f"La solicitud supera el límite de {MAX_TASK_CHARS} caracteres."},
                {"input_accepted": False, "character_count": len(task)},
                self._meta_observe()
            )

        normalized_type = self.classify(task, task_type)
        fingerprint = self.fingerprint(task)
        observation = {
            "input_accepted": True,
            "character_count": len(task),
            "fingerprint": fingerprint,
            "observed_at": now.isoformat(),
        }

        event_id, is_duplicate = self._reserve_event(
            fingerprint=fingerprint, task_type=normalized_type, now=now
        )
        if is_duplicate:
            decision = RuntimeDecision("CONSERVE", "recent_duplicate_request")
            output = {
                "message": "Solicitud repetida recientemente. Se conserva el estado para evitar trabajo duplicado.",
                "external_model_called": False,
                "external_action_performed": False,
            }
            return RuntimeResult(event_id, "CONSERVED", "local_intake",
                                 normalized_type, decision, output,
                                 observation, self._meta_observe())

        handler = self._handlers.get(normalized_type)
        if handler is None:
            decision = RuntimeDecision("HOLD", "no_handler_connected_for_task_type")
            status = "WAITING_FOR_CAPABILITY"
            output = {
                "message": "Solicitud recibida y registrada. No hay un ejecutor conectado para esta categoría.",
                "next_step": "connect_or_register_an_authorized_handler",
                "external_model_called": False,
                "external_action_performed": False,
            }
        else:
            try:
                handler_output = handler(task, normalized_type)
                if not isinstance(handler_output, dict):
                    raise TypeError("handler_output_must_be_dict")
                decision = RuntimeDecision("CONTINUE", "local_handler_completed")
                status = "COMPLETED"
                output = {
                    "result": handler_output,
                    "external_model_called": False,
                    "external_action_performed": False,
                }
            except Exception as exc:
                decision = RuntimeDecision("HOLD", "handler_execution_failed")
                status = "HELD"
                output = {
                    "message": "El ejecutor local no pudo completar la solicitud.",
                    "error_type": type(exc).__name__,
                    "external_model_called": False,
                    "external_action_performed": False,
                }

        self._finalize_event(event_id, status, decision)
        return RuntimeResult(event_id, status, "local_intake",
                             normalized_type, decision, output,
                             observation, self._meta_observe())

    @staticmethod
    def _validate_affective_source(source: str) -> str:
        allowed = {"runtime", "hardware_adapter", "software_adapter", "human_review"}
        if not isinstance(source, str) or source not in allowed:
            raise ValueError("unsupported_affective_observation_source")
        return source

    def record_affective_observation(
        self,
        signals: OperationalSignals,
        *,
        source: str = "runtime",
    ) -> dict:
        """Persist a privacy-minimized functional-affect observation.

        Only normalized indicators, labels, reasons, and meta-reflection are
        stored. Raw prompts, handler output, device identifiers, and personal
        data are not accepted or persisted by this method.
        """
        if not isinstance(signals, OperationalSignals):
            raise TypeError("signals_must_be_OperationalSignals")
        source = self._validate_affective_source(source)
        assessment = evaluate_affective_state(signals)
        observed_at = datetime.now(timezone.utc).isoformat()

        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            previous_row = db.execute(
                """SELECT positive_index, strain_index, confidence_index,
                labels_json, recommendation, reasons_json, strain_observed
                FROM affective_observations
                WHERE source=? ORDER BY id DESC LIMIT 1""",
                (source,),
            ).fetchone()
            previous = None
            if previous_row is not None:
                previous = AffectiveAssessment(
                    labels=tuple(json.loads(previous_row["labels_json"])),
                    positive_index=previous_row["positive_index"],
                    strain_index=(
                        previous_row["strain_index"]
                        if previous_row["strain_observed"] else None
                    ),
                    confidence_index=previous_row["confidence_index"],
                    recommendation=Recommendation(previous_row["recommendation"]),
                    reasons=tuple(json.loads(previous_row["reasons_json"])),
                )
            reflection = reflect_on_assessment(assessment, previous)
            reflection_json = json.dumps(
                reflection.to_dict(), sort_keys=True, separators=(",", ":")
            )
            cursor = db.execute(
                """INSERT INTO affective_observations
                (source, observed_at, positive_index, strain_index,
                 confidence_index, labels_json, recommendation,
                 reasons_json, trend, reflection_json, strain_observed)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    source,
                    observed_at,
                    assessment.positive_index,
                    assessment.strain_index if assessment.strain_index is not None else 0.0,
                    assessment.confidence_index,
                    json.dumps(assessment.labels),
                    assessment.recommendation.value,
                    json.dumps(assessment.reasons),
                    reflection.trend,
                    reflection_json,
                    int(assessment.strain_index is not None),
                ),
            )
            observation_id = int(cursor.lastrowid)

        return {
            "observation_id": observation_id,
            "source": source,
            "observed_at": observed_at,
            "assessment": assessment.to_dict(),
            "meta_reflection": reflection.to_dict(),
            "persistence": "metadata_only",
        }

    def affective_history(self, limit: int = 50, *, source: str | None = None) -> list[dict]:
        """Return recent affective metadata without raw task or sensor payloads."""
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 500:
            raise ValueError("invalid_affective_history_limit")
        if source is not None:
            source = self._validate_affective_source(source)
        with self._connect() as db:
            if source is None:
                rows = db.execute(
                    """SELECT id, source, observed_at, positive_index,
                    strain_index, strain_observed, confidence_index, labels_json,
                    recommendation, reasons_json, trend, reflection_json
                    FROM affective_observations ORDER BY id DESC LIMIT ?""",
                    (limit,),
                ).fetchall()
            else:
                rows = db.execute(
                    """SELECT id, source, observed_at, positive_index,
                    strain_index, strain_observed, confidence_index, labels_json,
                    recommendation, reasons_json, trend, reflection_json
                    FROM affective_observations WHERE source=?
                    ORDER BY id DESC LIMIT ?""",
                    (source, limit),
                ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["strain_index"] = (
                item["strain_index"] if item.pop("strain_observed") else None
            )
            item["labels"] = json.loads(item.pop("labels_json"))
            item["reasons"] = json.loads(item.pop("reasons_json"))
            item["meta_reflection"] = json.loads(item.pop("reflection_json"))
            result.append(item)
        return result

    def affective_metrics(self) -> dict:
        """Summarize persisted functional-affect observations."""
        with self._connect() as db:
            row = db.execute(
                """SELECT COUNT(*) AS total,
                SUM(CASE WHEN trend='improving' THEN 1 ELSE 0 END) AS improving,
                SUM(CASE WHEN trend='stable' THEN 1 ELSE 0 END) AS stable,
                SUM(CASE WHEN trend='degrading' THEN 1 ELSE 0 END) AS degrading,
                SUM(CASE WHEN recommendation='abstain' THEN 1 ELSE 0 END) AS abstentions
                FROM affective_observations"""
            ).fetchone()
            latest = db.execute(
                """SELECT source, observed_at, trend, recommendation
                FROM affective_observations ORDER BY id DESC LIMIT 1"""
            ).fetchone()
        total = int(row["total"] or 0)
        return {
            "total_observations": total,
            "improving": int(row["improving"] or 0),
            "stable": int(row["stable"] or 0),
            "degrading": int(row["degrading"] or 0),
            "abstentions": int(row["abstentions"] or 0),
            "latest": dict(latest) if latest else None,
            "raw_payloads_persisted": False,
            "scope": "functional_affect_metadata_only",
        }

    def history(self, limit: int = 50) -> list[dict]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 500:
            raise ValueError("invalid_history_limit")
        with self._connect() as db:
            rows = db.execute(
                """SELECT id, fingerprint, task_type, route, status,
                decision, reason, created_at FROM runtime_events
                ORDER BY id DESC LIMIT ?""", (limit,)
            ).fetchall()
        return [dict(row) for row in rows]

    def health(self) -> dict:
        """Return storage health without exposing user content or provider state."""
        try:
            with self._connect() as db:
                db.execute("SELECT 1").fetchone()
            return {
                "status": "READY",
                "storage": "sqlite",
                "external_model_adapters": 0,
                "external_actions_enabled": False,
                "affective_memory": "READY",
            }
        except Exception as exc:
            return {
                "status": "DEGRADED",
                "storage": "sqlite",
                "error_type": type(exc).__name__,
                "external_model_adapters": 0,
                "external_actions_enabled": False,
                "affective_memory": "DEGRADED",
            }

    def metrics(self) -> dict:
        with self._connect() as db:
            row = db.execute(
                """SELECT COUNT(*) AS total,
                SUM(CASE WHEN status='COMPLETED' THEN 1 ELSE 0 END) AS completed,
                SUM(CASE WHEN status='WAITING_FOR_CAPABILITY' THEN 1 ELSE 0 END) AS waiting,
                SUM(CASE WHEN status='CONSERVED' THEN 1 ELSE 0 END) AS conserved,
                SUM(CASE WHEN status='HELD' THEN 1 ELSE 0 END) AS held,
                SUM(CASE WHEN status='PROCESSING' THEN 1 ELSE 0 END) AS processing
                FROM runtime_events"""
            ).fetchone()
        total = int(row["total"] or 0)
        return {
            "total_events": total,
            "completed": int(row["completed"] or 0),
            "waiting_for_capability": int(row["waiting"] or 0),
            "conserved": int(row["conserved"] or 0),
            "held": int(row["held"] or 0),
            "processing": int(row["processing"] or 0),
            "completion_rate": round((row["completed"] or 0) / total, 4) if total else 0.0,
            "meta_observation": self._meta_observe(),
            "raw_task_text_persisted": False,
            "affective_memory": self.affective_metrics(),
        }
