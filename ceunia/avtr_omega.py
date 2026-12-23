"""CEUNIA AVTR Ω: safe, advisory mobility-context prototype.

Ranks user-provided route alternatives only. No vehicle sensors, control
commands, or replacement for certified driver-assistance systems.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Iterable

class PAAction(str, Enum):
    CONTINUE = "CONTINUE"
    REVIEW = "REVIEW"
    WAIT = "WAIT"
    STOP = "STOP"

@dataclass(frozen=True)
class RouteOption:
    route_id: str
    eta_minutes: float
    energy_wh: float
    risk_score: float
    data_confidence: float = 1.0
    accessible: bool = True

@dataclass(frozen=True)
class Evaluation:
    selected_route_id: str | None
    action: PAAction
    scores: dict[str, float]
    reasons: tuple[str, ...]
    requires_human_confirmation: bool = True
    advisory_only: bool = True

def _validate(x: RouteOption) -> None:
    if not x.route_id.strip():
        raise ValueError("route_id must be non-empty")
    if x.eta_minutes < 0 or x.energy_wh < 0:
        raise ValueError("ETA and energy must be non-negative")
    if not 0 <= x.risk_score <= 1 or not 0 <= x.data_confidence <= 1:
        raise ValueError("risk_score and data_confidence must be in [0, 1]")

def evaluate_routes(options: Iterable[RouteOption], *, max_risk: float = 0.35,
                    min_confidence: float = 0.60,
                    review_margin: float = 0.08) -> Evaluation:
    """Rank safe options with a transparent Punto Albedrío review gate."""
    items = list(options)
    if not items:
        return Evaluation(None, PAAction.WAIT, {}, ("No route alternatives supplied.",))
    for item in items:
        _validate(item)
    if not 0 <= max_risk <= 1 or not 0 <= min_confidence <= 1:
        raise ValueError("thresholds must be in [0, 1]")
    if review_margin < 0:
        raise ValueError("review_margin must be non-negative")
    eligible = [x for x in items if x.accessible and x.risk_score <= max_risk]
    if not eligible:
        return Evaluation(None, PAAction.STOP, {},
            ("No option satisfies accessibility and configured risk constraints.",))
    max_eta = max(max(x.eta_minutes for x in eligible), 1.0)
    max_energy = max(max(x.energy_wh for x in eligible), 1.0)
    scores = {x.route_id: 0.45*x.eta_minutes/max_eta
              + 0.25*x.energy_wh/max_energy + 0.30*x.risk_score for x in eligible}
    ranked = sorted(eligible, key=lambda x: scores[x.route_id])
    best = ranked[0]
    reasons = []
    low_confidence = any(x.data_confidence < min_confidence for x in ranked)
    close_choice = len(ranked) > 1 and scores[ranked[1].route_id] - scores[best.route_id] <= review_margin
    if low_confidence:
        reasons.append("At least one eligible option has insufficient data confidence.")
    if close_choice:
        reasons.append("Top alternatives are close; review context before choosing.")
    if low_confidence or close_choice:
        action = PAAction.REVIEW
    else:
        action = PAAction.CONTINUE
        reasons.append("Best-scoring eligible option is sufficiently differentiated.")
    reasons.append("Recommendation only: explicit human confirmation is required.")
    return Evaluation(best.route_id, action, scores, tuple(reasons))

def to_record(result: Evaluation) -> dict[str, object]:
    """Return an audit-friendly JSON-serializable record."""
    return {"selected_route_id": result.selected_route_id,
            "action": result.action.value,
            "scores": dict(sorted(result.scores.items())),
            "reasons": list(result.reasons),
            "requires_human_confirmation": result.requires_human_confirmation,
            "advisory_only": result.advisory_only}
