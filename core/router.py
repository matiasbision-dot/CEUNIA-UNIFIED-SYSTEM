"""Deterministic, capability-aware CEUNIA model router.

The registry describes candidates; it does not prove provider connectivity.
Live availability must be supplied by a trusted health check or caller.
"""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from threading import RLock
from typing import Mapping


@dataclass(frozen=True)
class ModelProfile:
    name: str
    capabilities: frozenset[str]
    enabled: bool = True
    priority: int = 100
    max_context_tokens: int | None = None


DEFAULT_MODELS = {
    "openai": ModelProfile("openai", frozenset({"general", "analysis", "code", "creative"}), True, 100),
    "claude": ModelProfile("claude", frozenset({"general", "analysis", "code", "creative"}), True, 100),
}

TASK_ALIASES = {
    "chat": "general", "conversation": "general", "reasoning": "analysis",
    "research": "analysis", "programming": "code", "writing": "creative",
}
TASK_FALLBACKS = {
    "code": ("analysis", "general"),
    "creative": ("general",),
    "analysis": ("general",),
    "general": (),
}


class CEUNIARouter:
    def __init__(self, models: Mapping[str, ModelProfile] | None = None):
        self.models = dict(models or DEFAULT_MODELS)
        self.history: list[dict] = []
        self._lock = RLock()

    def register_model(self, profile: ModelProfile) -> None:
        if not isinstance(profile, ModelProfile) or not profile.name.strip():
            raise ValueError("valid_model_profile_required")
        with self._lock:
            self.models[profile.name] = profile

    def select_model(self, task_type="general", *, available: Mapping[str, bool] | None = None,
                     required_capabilities=(), exclude=(), preferred=()):
        if not isinstance(task_type, str) or not task_type.strip():
            raise ValueError("task_type_required")
        task = TASK_ALIASES.get(task_type.strip().lower(), task_type.strip().lower())
        required = set(required_capabilities) | {task}
        excluded = set(exclude)
        preferred = tuple(preferred)
        availability = dict(available or {})
        candidates = []
        for name, profile in self.models.items():
            if not profile.enabled or name in excluded:
                continue
            if not profile.capabilities.issuperset(required):
                continue
            # Unknown availability is not treated as verified live availability.
            if availability.get(name, False) is not True:
                continue
            preference_rank = preferred.index(name) if name in preferred else len(preferred)
            candidates.append((preference_rank, profile.priority, name))
        if not candidates:
            for fallback_task in TASK_FALLBACKS.get(task, ("general",)):
                fallback_required = (set(required_capabilities) | {fallback_task})
                for name, profile in self.models.items():
                    if (profile.enabled and name not in excluded
                        and profile.capabilities.issuperset(fallback_required)
                        and availability.get(name, False) is True):
                        preference_rank = preferred.index(name) if name in preferred else len(preferred)
                        candidates.append((preference_rank, profile.priority, name))
                if candidates:
                    break
        if not candidates:
            selected, reason = None, "no_enabled_healthy_model_matches_requirements"
        else:
            selected = sorted(candidates)[0][2]
            reason = "capability_and_health_match"
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "task_type": task,
            "selected_model": selected,
            "reason": reason,
            "required_capabilities": sorted(required),
            "available_models": sorted(k for k, v in availability.items() if v is True),
        }
        with self._lock:
            self.history.append(record)
        return selected

    def route(self, task_type="general", **kwargs):
        selected = self.select_model(task_type, **kwargs)
        record = self.get_history()[-1]
        return {"selected_model": selected, "status": "ROUTED" if selected else "ABSTAIN",
                "reason": record["reason"], "task_type": record["task_type"]}

    def get_history(self):
        with self._lock:
            return [dict(item) for item in self.history]


router = CEUNIARouter()


def ceunia_router(task_type="general", **kwargs):
    return router.select_model(task_type, **kwargs)
