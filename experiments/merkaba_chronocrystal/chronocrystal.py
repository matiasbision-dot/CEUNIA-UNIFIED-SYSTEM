"""Small, dependency-free temporal kernel for CEUNIA Chronocrystal.
Descriptive statistics only. No physical, causal, or predictive claims.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
from math import isfinite
from typing import Iterable

@dataclass(frozen=True)
class TemporalFeatures:
    n: int
    mean: float
    variance: float
    autocorrelation: dict[int, float | None]
    dominant_lag: int | None
    recurrence_rate: float
    tolerance: float

def _finite_series(values: Iterable[float], min_points: int) -> list[float]:
    data = [float(value) for value in values]
    if len(data) < min_points:
        raise ValueError(f"at least {min_points} observations are required")
    if not all(isfinite(value) for value in data):
        raise ValueError("series must contain only finite numeric values")
    return data

def analyze_series(values: Iterable[float], *, max_lag: int = 15, tolerance: float = 0.05, min_points: int = 4) -> TemporalFeatures:
    """Describe recurrence and lagged dependence in an ordered time series.
    Recurrence is the share of distinct pairs within tolerance. Correlations
    are lagged, population-centered correlations; constant series return None.
    """
    if max_lag < 1:
        raise ValueError("max_lag must be >= 1")
    if tolerance < 0 or not isfinite(tolerance):
        raise ValueError("tolerance must be finite and >= 0")
    data = _finite_series(values, min_points)
    n = len(data)
    mean = sum(data) / n
    centered = [value - mean for value in data]
    variance = sum(value * value for value in centered) / n
    correlations: dict[int, float | None] = {}
    for lag in range(1, min(max_lag, n - 1) + 1):
        if variance == 0:
            correlations[lag] = None
        else:
            numerator = sum(centered[i] * centered[i - lag] for i in range(lag, n))
            correlations[lag] = numerator / ((n - lag) * variance)
    positive = [(lag, corr) for lag, corr in correlations.items() if corr is not None and corr > 0]
    dominant_lag = max(positive, key=lambda item: item[1])[0] if positive else None
    pairs = n * (n - 1) // 2
    recurrent = sum(1 for i in range(n) for j in range(i + 1, n) if abs(data[i] - data[j]) <= tolerance)
    return TemporalFeatures(n, mean, variance, correlations, dominant_lag, recurrent / pairs, tolerance)

def point_albedrio(*, data_quality: str, calibration_valid: bool, candidate_error: float | None, baseline_error: float | None, out_of_sample_validated: bool = False) -> dict[str, str]:
    """Return a consultative, fail-closed PA recommendation."""
    if data_quality not in {"valid", "degraded", "invalid"}:
        raise ValueError("data_quality must be valid, degraded, or invalid")
    if data_quality == "invalid" or candidate_error is None or baseline_error is None:
        return {"recommendation": "ABSTAIN", "reason": "missing_or_invalid_evidence"}
    if not isfinite(candidate_error) or not isfinite(baseline_error):
        return {"recommendation": "ABSTAIN", "reason": "non_finite_error"}
    if data_quality == 'degraded' or not calibration_valid:
        return {"recommendation": "RECALIBRATE", "reason": "quality_or_calibration_gate"}
    if candidate_error >= baseline_error:
        return {"recommendation": "CONTINUE", "reason": "candidate_not_better_than_baseline"}
    if not out_of_sample_validated:
        return {"recommendation": "CONTINUE", "reason": "shadow_mode_until_oos_validation"}
    return {"recommendation": "CONTINUE", "reason": "validated_candidate_requires_separate_authorization"}

def features_as_dict(features: TemporalFeatures) -> dict:
    return asdict(features)