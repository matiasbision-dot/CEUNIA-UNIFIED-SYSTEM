"""Núcleo inicial de NEOHÉNESIS LAB Ω.

La generación de alternativas es heurística y explícita; no implica conciencia,
aprendizaje autónomo ni validación semántica externa.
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
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


@dataclass
class Cycle:
    cycle_id: str
    created_at: str
    human_input: str
    representation: dict
    possibilities: list[dict]
    point_albedrio: dict
    decision: dict
    previous_hash: str
    record_hash: str


class Neoh enesisLab:
    """Pipeline CAPTURE → REPRESENT → GENERATE → SIMULATE → ALBEDRÍO → TRACE."""

    def __init__(self, journal_path: str | Path | None = None):
        self.journal_path = Path(journal_path) if journal_path else None
        self.cycles: list[Cycle] = []
        self._last_hash = "GENESIS"

    def represent(self, experience: str) -> dict:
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
            "original_text": text,
            "word_count": len(words),
            "markers": markers,
            "epistemic_status": "representacion_heuristica_no_diagnostica",
        }

    def generate(self, representation: dict) -> list[dict]:
        text = representation["original_text"]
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
        # Simulación estructural, no predicción empírica.
        return [
            {
                **p,
                "reversibility": "alta" if p["id"] in {"P1", "P2", "P4"} else "media",
                "external_effect": "ninguno_sin_autorizacion",
                "evidence_required": "respuesta_humana_o_dato_observable",
            }
            for p in possibilities
        ]

    def point_albedrio(self, possibilities: list[dict]) -> dict:
        return {
            "status": "awaiting_human_choice",
            "options": [p["id"] for p in possibilities],
            "execution_authorized": False,
            "rule": "La generación y simulación no autorizan acciones.",
        }

    def run(self, experience: str, selected_option: str | None = None,
            human_authorized: bool = False) -> dict:
        representation = self.represent(experience)
        possibilities = self.simulate(self.generate(representation))
        gate = self.point_albedrio(possibilities)

        valid_ids = {p["id"] for p in possibilities}
        if selected_option is not None and selected_option not in valid_ids:
            raise ValueError(f"Opción desconocida: {selected_option}")

        authorized = bool(selected_option and human_authorized)
        decision = {
            "selected_option": selected_option,
            "human_authorized": bool(human_authorized),
            "status": "authorized_for_next_step" if authorized else "not_authorized",
            "execution_performed": False,
            "note": "El prototipo no ejecuta acciones externas.",
        }
        gate["status"] = "human_authorized" if authorized else "awaiting_human_choice"
        gate["execution_authorized"] = authorized

        payload = {
            "cycle_id": str(uuid.uuid4()),
            "created_at": utc_now(),
            "human_input": experience.strip(),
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

    def verify_chain(self) -> dict:
        previous = "GENESIS"
        verified = True
        for cycle in self.cycles:
            data = asdict(cycle)
            claimed = data.pop("record_hash")
            if data["previous_hash"] != previous:
                verified = False
            actual = sha256(canonical_json(data).encode("utf-8")).hexdigest()
            if actual != claimed:
                verified = False
            previous = claimed
        return {"verified": verified, "cycles_checked": len(self.cycles),
                "last_hash": previous}
