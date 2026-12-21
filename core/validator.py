"""Structured CEUNIA input validator with explicit findings and abstention.

This module performs deterministic structural checks. It does not claim to
verify truth, factual correctness, ethics, or subjective consciousness.
"""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from math import isfinite
from threading import RLock
from typing import Any, Iterable, Mapping


@dataclass(frozen=True)
class ValidationResult:
    status: str
    valid: bool
    score: float
    coherence: float
    risk: str
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    checks: dict[str, bool]
    checked_at: str

    def to_dict(self):
        result = asdict(self)
        result["errors"] = list(self.errors)
        result["warnings"] = list(self.warnings)
        return result


class CEUNIAValidator:
    def __init__(self, *, max_text_length=100_000, required_fields: Iterable[str] = ()):
        if isinstance(max_text_length, bool) or not isinstance(max_text_length, int) or max_text_length < 1:
            raise ValueError("max_text_length_must_be_positive_integer")
        self.max_text_length = max_text_length
        self.required_fields = tuple(required_fields)
        self.history: list[dict] = []
        self._lock = RLock()

    def evaluate(self, data: Any, *, required_fields: Iterable[str] | None = None,
                 expected_type: type | tuple[type, ...] | None = None) -> dict:
        errors: list[str] = []
        warnings: list[str] = []
        checks = {"present": data is not None, "type": True, "size": True,
                  "required_fields": True, "finite_numbers": True}
        if data is None:
            errors.append("input_missing")
        if expected_type is not None and data is not None and not isinstance(data, expected_type):
            checks["type"] = False
            errors.append("unexpected_input_type")
        if isinstance(data, str):
            if not data.strip():
                errors.append("empty_text")
            if len(data) > self.max_text_length:
                checks["size"] = False
                errors.append("input_exceeds_max_text_length")
        if isinstance(data, (dict, list, tuple, set)) and len(data) == 0:
            errors.append("empty_collection")
        fields = tuple(self.required_fields if required_fields is None else required_fields)
        if fields:
            if not isinstance(data, Mapping):
                checks["required_fields"] = False
                errors.append("required_fields_need_mapping_input")
            else:
                missing = [field for field in fields if field not in data or data[field] is None
                           or (isinstance(data[field], str) and not data[field].strip())]
                if missing:
                    checks["required_fields"] = False
                    errors.extend("missing_required_field:" + str(field) for field in missing)
        numeric_values = []
        if isinstance(data, Mapping):
            numeric_values = [value for value in data.values() if isinstance(value, float)]
        elif isinstance(data, (list, tuple, set)):
            numeric_values = [value for value in data if isinstance(value, float)]
        if any(not isfinite(value) for value in numeric_values):
            checks["finite_numbers"] = False
            errors.append("non_finite_numeric_value")
        if isinstance(data, Mapping):
            if "decision" in data and "authorization" not in data:
                warnings.append("decision_present_without_explicit_authorization_field")
            if data.get("status") in {"validated", "approved", "authorized"}:
                warnings.append("unsubstantiated_trust_label_in_input")
        if errors:
            status, risk = "rejected", "high"
        elif warnings:
            status, risk = "review_required", "medium"
        else:
            status, risk = "accepted_within_declared_checks", "low"
        passed = sum(checks.values())
        coherence = passed / len(checks)
        score = max(0.0, coherence - min(0.5, 0.1 * len(errors) + 0.05 * len(warnings)))
        result = ValidationResult(
            status, not errors, round(score, 4), round(coherence, 4), risk,
            tuple(errors), tuple(warnings), checks, datetime.now(timezone.utc).isoformat()
        ).to_dict()
        with self._lock:
            self.history.append(result)
        return result

    def get_history(self):
        with self._lock:
            return [dict(item) for item in self.history]


validator = CEUNIAValidator()


def validate(data, **kwargs):
    return validator.evaluate(data, **kwargs)
