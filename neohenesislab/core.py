"""NEOHÉNESIS LAB Ω: privacy-minimized local co-creation prototype.

Heuristic representation only. No semantic validation, external model calls,
authentication, real authorization or external action execution.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any
import json
import re
import uuid


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical_json(value: Any) -> str:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False
    )


@dataclass
class Cycle:
    cycle_id: str
    created_at: str
    input_sha256: str
    representation: dict
    possibilities: list[dict]
    point_albedrio: dict
    decision: dict
    previous_hash: str
    record_hash: str


class NeohenesisLab:
    """CAPTURE → REPRESENT → GENERATE → SIMULATE → ALBEDRÍO → TRACE."""

    def __init__(self, journal_path: str | Path | None = None):
        self.journal_path = Path(journal_path) if journal_path else None
        self.cycles: list[Cycle] = []
        self._last_hash = "GENESIS"
        if self.journal_path is not None and self.journal_path.exists():
            verification = self.verify_chain()
            if not verification["verified"]:
                raise ValueError(f"journal_integrity_error:{verification['reason']}")
            self._last_hash = verification["last_hash"]

    def represent(self, experience: str) -> dict:
        if not isinstance(experience, str):
            raise TypeError("La experiencia debe ser texto.")
        text = experience.strip()
        if not text:
            raise ValueError("La experiencia no puede estar vacía.")
        words = re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ]+", text.lower())
        markers = {
            "emotion_words": [w for w in words if w in {
                "alegría", "miedo", "enojo", "tristeza", "ansiedad",
                "calma", "amor", "incertidumbre", "esperanza", "frustración"
            }],
            "intention_markers": [w for w in words if w in {
                "quiero", "necesito", "busco", "intento", "decidí", "deseo"
            }],
            "uncertainty_markers": [w for w in words if w in {
                "quizás", "quizas", "talvez", "tal", "todavía", "aún", "no sé"
            }],
        }
        return {
            "input_sha256": sha256(text.encode("utf-8")).hexdigest(),
            "character_count": len(text),
            "word_count": len(words),
            "markers": markers,
            "epistemic_status": "representacion_heuristica_no_diagnostica",
        }

    def generate(self, representation: dict) -> list[dict]:
        return [
            {
                "id": "P1",
                "type": "clarification",
                "proposal": "Precisar qué parte de la experiencia necesita mayor comprensión.",
                "question": "¿Qué aspecto concreto tiene más importancia para vos?",
                "basis": "La experiencia original requiere contextualización.",
            },
            {
                "id": "P2",
                "type": "reframing",
                "proposal": "Construir una segunda interpretación y contrastarla con la primera.",
                "question": "¿Qué otra explicación sería compatible con lo que observaste?",
                "basis": "Exploración de interpretaciones alternativas; no afirma que sean verdaderas.",
            },
            {
                "id": "P3",
                "type": "small_experiment",
                "proposal": "Diseñar una acción pequeña, reversible y observable para obtener información.",
                "question": "¿Qué podrías probar sin asumir un compromiso irreversible?",
                "basis": "La experiencia puede explorarse mediante evidencia nueva.",
            },
            {
                "id": "P4",
                "type": "meaning",
                "proposal": "Separar lo ocurrido, lo sentido y el significado atribuido.",
                "question": "¿Qué parte es un hecho, qué parte una sensación y qué parte una interpretación?",
                "basis": "Distinguir observación de interpretación.",
            },
        ]

    def simulate(self, possibilities: list[dict]) -> list[dict]:
        return [
            {
                **p,
                "reversibility": "alta" if p["id"] in {"P1", "P2", "P4"} else "media",
                "external_effect": "ninguno",
                "evidence_required": "respuesta_humana_o_dato_observable",
            }
            for p in possibilities
        ]

    def point_albedrio(self, possibilities: list[dict]) -> dict:
        return {
            "status": "awaiting_human_choice",
            "options": [p["id"] for p in possibilities],
            "execution_authorized": False,
            "rule": "La deliberación no concede permisos ni autoriza acciones.",
        }

    def run(self, experience: str, selected_option: str | None = None,
            human_authorized: bool = False) -> dict:
        representation = self.represent(experience)
        possibilities = self.simulate(self.generate(representation))
        gate = self.point_albedrio(possibilities)

        valid_ids = {p["id"] for p in possibilities}
        if selected_option is not None and selected_option not in valid_ids:
            raise ValueError(f"Opción desconocida: {selected_option}")

        caller_asserted_approval = bool(selected_option and human_authorized)
        decision = {
            "selected_option": selected_option,
            "caller_asserted_approval": caller_asserted_approval,
            "status": (
                "choice_recorded_not_authorized"
                if caller_asserted_approval else "awaiting_human_choice"
            ),
            "execution_performed": False,
            "note": (
                "human_authorized es un indicador de prueba aportado por el llamador; "
                "no acredita identidad, consentimiento autenticado ni permiso."
            ),
        }
        if selected_option is not None:
            gate["status"] = "choice_recorded"
        # This prototype never grants execution authorization.
        gate["execution_authorized"] = False

        payload = {
            "cycle_id": str(uuid.uuid4()),
            "created_at": utc_now(),
            "input_sha256": representation["input_sha256"],
            "representation": representation,
            "possibilities": possibilities,
            "point_albedrio": gate,
            "decision": decision,
            "previous_hash": self._last_hash,
        }
        digest = sha256(canonical_json(payload).encode("utf-8")).hexdigest()
        cycle = Cycle(**payload, record_hash=digest)
        self.cycles.append(cycle)
        self._last_hash = digest
        self._append(cycle)
        return asdict(cycle)

    def _append(self, cycle: Cycle) -> None:
        if self.journal_path is None:
            return
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        with self.journal_path.open("a", encoding="utf-8") as stream:
            stream.write(canonical_json(asdict(cycle)) + "\n")

    @staticmethod
    def _verify_records(records: list[dict]) -> dict:
        previous = "GENESIS"
        for index, data in enumerate(records):
            if not isinstance(data, dict) or "record_hash" not in data:
                return {"verified": False, "cycles_checked": index, "reason": "record_malformed"}
            record = dict(data)
            claimed = record.pop("record_hash")
            if record.get("previous_hash") != previous:
                return {"verified": False, "cycles_checked": index, "reason": "chain_link_mismatch"}
            try:
                actual = sha256(canonical_json(record).encode("utf-8")).hexdigest()
            except (TypeError, ValueError):
                return {"verified": False, "cycles_checked": index, "reason": "record_not_canonicalizable"}
            if actual != claimed:
                return {"verified": False, "cycles_checked": index, "reason": "record_hash_mismatch"}
            previous = claimed
        return {"verified": True, "cycles_checked": len(records), "last_hash": previous}

    def verify_chain(self) -> dict:
        if self.journal_path is not None and self.journal_path.exists():
            records = []
            try:
                for line in self.journal_path.read_text(encoding="utf-8").splitlines():
                    if line.strip():
                        records.append(json.loads(line))
            except (OSError, json.JSONDecodeError):
                return {"verified": False, "cycles_checked": len(records), "reason": "journal_unreadable"}
            return self._verify_records(records)
        return self._verify_records([asdict(cycle) for cycle in self.cycles])
