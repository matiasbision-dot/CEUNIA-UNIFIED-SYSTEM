"""Evidence-based model routing for CEUNIA.

Only comparable, finite held-out observations can influence selection.
Insufficient evidence produces deterministic round-robin fallback.
"""
from collections import defaultdict
from datetime import datetime, timezone
from math import isfinite


class EvidenceRouter:
    def __init__(self, models=("openai", "claude"), min_samples=20):
        models = tuple(models)
        if not models or any(not isinstance(m, str) or not m.strip() for m in models):
            raise ValueError("models must be non-empty strings")
        if len(set(models)) != len(models):
            raise ValueError("models must be unique")
        if isinstance(min_samples, bool) or not isinstance(min_samples, int) or min_samples < 1:
            raise ValueError("min_samples must be an integer >= 1")
        self.models = models
        self.min_samples = min_samples
        self._scores = defaultdict(list)
        self._cursor = 0
        self.history = []

    def record_result(self, *, model, task_type, metric, value, dataset_id, split="validation"):
        if model not in self.models:
            raise ValueError("unknown model")
        if any(not isinstance(v, str) or not v.strip() for v in (task_type, metric, dataset_id)):
            raise ValueError("task_type, metric, and dataset_id must be non-empty strings")
        if split not in ("validation", "test"):
            raise ValueError("training-set results cannot drive routing")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(float(value)):
            raise ValueError("metric value must be a finite number, not bool")
        key = (task_type, metric, dataset_id, split, model)
        self._scores[key].append(float(value))

    def select_model(self, task_type="general", metric="loss", dataset_id="default",
                     split="validation", *, lower_is_better=None):
        if lower_is_better is not None and not isinstance(lower_is_better, bool):
            raise ValueError("lower_is_better must be explicitly True or False")
        if split not in ("validation", "test"):
            raise ValueError("routing requires validation or test split")
        comparable = {}
        for model in self.models:
            values = self._scores.get((task_type, metric, dataset_id, split, model), [])
            if len(values) >= self.min_samples:
                comparable[model] = sum(values) / len(values)

        if comparable and lower_is_better is None:
            raise ValueError("metric direction must be explicit when evidence is sufficient")
        if comparable:
            best = (min if lower_is_better else max)(comparable.values())
            selected = sorted(m for m, value in comparable.items() if value == best)[0]
            reason = "best_mean_on_comparable_held_out_results"
        else:
            selected = self.models[self._cursor % len(self.models)]
            self._cursor += 1
            reason = "insufficient_comparable_evidence_round_robin_fallback"

        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "task_type": task_type, "metric": metric, "dataset_id": dataset_id,
            "split": split, "lower_is_better": lower_is_better,
            "selected_model": selected, "reason": reason,
            "sample_counts": {
                model: len(self._scores.get((task_type, metric, dataset_id, split, model), []))
                for model in self.models
            },
        }
        self.history.append(event)
        return selected

    def get_history(self):
        return list(self.history)
