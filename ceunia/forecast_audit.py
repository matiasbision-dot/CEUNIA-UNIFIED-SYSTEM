"""Auditable forecast ledger for CEUNIA Meta-MAA.

Forecasts are registered before outcomes and scored only after settlement.
This module evaluates performance; it does not tune models or trigger actions.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class ForecastRecord:
    forecast_id: str
    issued_at: datetime
    predicted_value: float
    baseline_predicted_value: float


class ForecastAudit:
    """Bounded, append-only-in-memory ledger for prequential forecast evaluation."""

    def __init__(self, *, history_limit: int = 256) -> None:
        if isinstance(history_limit, bool) or not isinstance(history_limit, int) or history_limit < 1:
            raise ValueError("history_limit_must_be_positive_integer")
        self.history_limit = history_limit
        self._pending: dict[str, ForecastRecord] = {}
        self._seen_forecast_ids: set[str] = set()
        self._settled: deque[dict[str, Any]] = deque(maxlen=history_limit)
        self._last_issue: datetime | None = None
        self._last_settlement: datetime | None = None

    @staticmethod
    def _number(name: str, value: float) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError(f"{name}_must_be_finite_nonnegative_number")
        return float(value)

    @staticmethod
    def _timestamp(name: str, value: datetime) -> None:
        if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{name}_must_be_timezone_aware")

    def issue(
        self, forecast_id: str, *, issued_at: datetime,
        predicted_value: float, baseline_predicted_value: float,
    ) -> dict[str, Any]:
        if not isinstance(forecast_id, str) or not forecast_id.strip():
            raise ValueError("forecast_id_must_be_nonempty_string")
        self._timestamp("issued_at", issued_at)
        predicted = self._number("predicted_value", predicted_value)
        baseline = self._number("baseline_predicted_value", baseline_predicted_value)
        if forecast_id in self._seen_forecast_ids:
            raise ValueError("forecast_id_must_be_unique")
        if self._last_issue is not None and issued_at <= self._last_issue:
            raise ValueError("forecast_issue_times_must_be_strictly_chronological")
        self._pending[forecast_id] = ForecastRecord(forecast_id, issued_at, predicted, baseline)
        self._seen_forecast_ids.add(forecast_id)
        self._last_issue = issued_at
        return {"forecast_id": forecast_id, "status": "ISSUED_PENDING_OUTCOME"}

    def settle(self, forecast_id: str, *, observed_at: datetime, observed_value: float) -> dict[str, Any]:
        if forecast_id not in self._pending:
            raise ValueError("unknown_or_already_settled_forecast_id")
        self._timestamp("observed_at", observed_at)
        observed = self._number("observed_value", observed_value)
        record = self._pending[forecast_id]
        if observed_at <= record.issued_at:
            raise ValueError("outcome_must_follow_forecast_issue")
        if self._last_settlement is not None and observed_at <= self._last_settlement:
            raise ValueError("settlement_times_must_be_strictly_chronological")
        row = {
            "forecast_id": record.forecast_id,
            "issued_at": record.issued_at.isoformat(),
            "observed_at": observed_at.isoformat(),
            "predicted_value": record.predicted_value,
            "baseline_predicted_value": record.baseline_predicted_value,
            "observed_value": observed,
            "absolute_error": abs(observed - record.predicted_value),
            "signed_error": observed - record.predicted_value,
            "baseline_absolute_error": abs(observed - record.baseline_predicted_value),
        }
        self._settled.append(row)
        del self._pending[forecast_id]
        self._last_settlement = observed_at
        return dict(row)

    def metrics(self) -> dict[str, Any]:
        rows = list(self._settled)
        if not rows:
            return {
                "n_settled": 0, "n_pending": len(self._pending),
                "mae": None, "mean_signed_error": None,
                "baseline_mae": None, "skill_vs_baseline": None,
                "status": "INSUFFICIENT_OUTCOMES",
            }
        mae = sum(row["absolute_error"] for row in rows) / len(rows)
        bias = sum(row["signed_error"] for row in rows) / len(rows)
        baseline_mae = sum(row["baseline_absolute_error"] for row in rows) / len(rows)
        skill = None if baseline_mae == 0 else 1.0 - mae / baseline_mae
        return {
            "n_settled": len(rows),
            "n_pending": len(self._pending),
            "history_limit": self.history_limit,
            "mae": mae,
            "mean_signed_error": bias,
            "baseline_mae": baseline_mae,
            "skill_vs_baseline": skill,
            "status": "DESCRIPTIVE_ONLY_NOT_VALIDATION",
        }
