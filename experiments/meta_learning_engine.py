"""Experimental meta-learning engine for CEUNIA.

This module is deliberately small, deterministic, and side-effect free except
for the explicit JSONL ledger writer. It is a research harness, not production
autonomy and not evidence of efficacy.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
from typing import Iterable, Mapping, Optional


VALID_ACTIONS = {"continue", "modify", "combine", "revert", "stop", "wait"}


@dataclass(frozen=True)
class Episode:
    episode_id: str
    task_family: str
    strategy: str
    loss: float
    cost: float = 1.0
    split: str = "train"
    context: str = "default"

    def __post_init__(self):
        if not self.episode_id or not self.task_family or not self.strategy:
            raise ValueError("episode_id, task_family and strategy are required")
        if not math.isfinite(self.loss) or self.loss < 0:
            raise ValueError("loss must be finite and non-negative")
        if not math.isfinite(self.cost) or self.cost < 0:
            raise ValueError("cost must be finite and non-negative")
        if self.split not in {"train", "validation", "test", "transfer"}:
            raise ValueError("invalid split")


@dataclass(frozen=True)
class PAReview:
    action: str
    selected_strategy: str
    reason: str
    evidence_count: int
    uncertainty: str
    reversible: bool = True

    def __post_init__(self):
        if self.action not in VALID_ACTIONS:
            raise ValueError(f"action must be one of {sorted(VALID_ACTIONS)}")


class EpisodeMemory:
    """Append-only in-memory episode store with deterministic JSONL export."""

    def __init__(self):
        self._episodes = []
        self._ids = set()

    def add(self, episode: Episode) -> None:
        if episode.episode_id in self._ids:
            raise ValueError(f"duplicate episode_id: {episode.episode_id}")
        self._episodes.append(episode)
        self._ids.add(episode.episode_id)

    def episodes(self, *, split: Optional[str] = None):
        rows = self._episodes
        return tuple(e for e in rows if split is None or e.split == split)

    def summary(self, *, split: str = "train"):
        grouped = {}
        for item in self.episodes(split=split):
            grouped.setdefault(item.strategy, []).append(item.loss)
        return {
            name: {
                "n": len(values),
                "mean_loss": sum(values) / len(values),
            }
            for name, values in sorted(grouped.items())
        }

    def export_jsonl(self, path: str | Path) -> str:
        """Write a hash-chained ledger; return final chain hash."""
        previous = "0" * 64
        lines = []
        for episode in self._episodes:
            payload = asdict(episode)
            canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
            digest = hashlib.sha256((previous + canonical).encode("utf-8")).hexdigest()
            record = {"previous_hash": previous, "record_hash": digest, "episode": payload}
            lines.append(json.dumps(record, sort_keys=True, separators=(",", ":")))
            previous = digest
        Path(path).write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        return previous


def compare_strategies(memory: EpisodeMemory, *, min_episodes: int = 3,
                       split: str = "validation") -> Mapping[str, object]:
    """Compare strategies on the requested split only; lower loss is better."""
    if min_episodes < 1:
        raise ValueError("min_episodes must be positive")
    if split not in {"train", "validation"}:
        raise ValueError(
            "Strategy selection is restricted to train/validation; "
            "test and transfer are holdout-only."
        )
    stats = memory.summary(split=split)
    eligible = {k: v for k, v in stats.items() if v["n"] >= min_episodes}
    ranked = sorted(eligible.items(), key=lambda kv: (kv[1]["mean_loss"], kv[0]))
    if not ranked:
        return {"status": "insufficient_evidence", "ranking": [], "best": None}
    return {
        "status": "comparable",
        "ranking": [{"strategy": k, **v} for k, v in ranked],
        "best": ranked[0][0],
        "runner_up": ranked[1][0] if len(ranked) > 1 else None,
        "evidence_count": sum(v["n"] for v in eligible.values()),
    }


def punto_albedrio_review(memory: EpisodeMemory, current_strategy: str,
                          *, min_episodes: int = 3,
                          minimum_relative_gain: float = 0.05) -> PAReview:
    """Recommend, but never silently execute, a strategy change."""
    if not 0 <= minimum_relative_gain < 1:
        raise ValueError("minimum_relative_gain must be in [0, 1)")
    comparison = compare_strategies(memory, min_episodes=min_episodes)
    if comparison["status"] != "comparable":
        return PAReview("wait", current_strategy,
                        "Insufficient validation evidence; retain current method.",
                        0, "high")
    ranking = comparison["ranking"]
    current = next((x for x in ranking if x["strategy"] == current_strategy), None)
    best = ranking[0]
    count = comparison["evidence_count"]
    if best["strategy"] == current_strategy or current is None:
        action = "continue" if current is not None else "wait"
        reason = "Current strategy is best among eligible methods." if current else "Current strategy lacks validation evidence."
        return PAReview(action, current_strategy, reason, count,
                        "low" if count >= 12 else "medium")
    gain = (current["mean_loss"] - best["mean_loss"]) / max(current["mean_loss"], 1e-12)
    if gain < minimum_relative_gain:
        return PAReview("wait", current_strategy,
                        "Observed gain is below the predeclared practical threshold.",
                        count, "medium")
    uncertainty = "medium" if count < 12 else "low"
    return PAReview("modify", best["strategy"],
                    f"Validation loss improved by {gain:.1%}; independent test is still required.",
                    count, uncertainty)


def evaluate_holdout(memory: EpisodeMemory, strategy: str, *, split: str = "test"):
    """Return holdout metrics without allowing them to influence PA selection."""
    values = [e for e in memory.episodes(split=split) if e.strategy == strategy]
    if not values:
        return {"status": "no_holdout_data", "strategy": strategy, "n": 0}
    return {
        "status": "descriptive_only",
        "strategy": strategy,
        "n": len(values),
        "mean_loss": sum(e.loss for e in values) / len(values),
        "mean_cost": sum(e.cost for e in values) / len(values),
    }


def verify_jsonl_chain(path: str | Path) -> bool:
    previous = "0" * 64
    try:
        for raw in Path(path).read_text(encoding="utf-8").splitlines():
            record = json.loads(raw)
            if record["previous_hash"] != previous:
                return False
            canonical = json.dumps(record["episode"], sort_keys=True, separators=(",", ":"))
            expected = hashlib.sha256((previous + canonical).encode("utf-8")).hexdigest()
            if record["record_hash"] != expected:
                return False
            previous = expected
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False
