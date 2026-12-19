"""Read-only discovery of recurring patterns and probabilistic transfer.

Observed outcomes and simulated counterfactuals are kept in separate evidence
channels. Estimates are descriptive, not causal claims or execution authority.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from math import sqrt, isfinite
from typing import Any, Iterable, Mapping


@dataclass(frozen=True)
class PatternObservation:
    observation_id: str
    context: Mapping[str, str]
    pattern: tuple[str, ...]
    outcome: bool
    source: str  # "observed" or "simulated"

    def __post_init__(self) -> None:
        if not isinstance(self.observation_id, str) or not self.observation_id.strip():
            raise ValueError("observation_id must be non-empty")
        if not isinstance(self.source, str) or self.source not in {"observed", "simulated"}:
            raise ValueError("source must be 'observed' or 'simulated'")
        if type(self.outcome) is not bool:
            raise ValueError("outcome must be boolean")
        if (not isinstance(self.pattern, tuple) or not self.pattern
                or any(not isinstance(item, str) or not item.strip() for item in self.pattern)):
            raise ValueError("pattern must contain non-empty string features")
        if len(set(self.pattern)) != len(self.pattern):
            raise ValueError("duplicate pattern features are not allowed")
        if not isinstance(self.context, Mapping) or any(
            not isinstance(k, str) or not k.strip()
            or not isinstance(v, str) or not v.strip()
            for k, v in self.context.items()
        ):
            raise ValueError("context keys and values must be non-empty strings")


@dataclass(frozen=True)
class PatternEstimate:
    pattern: tuple[str, ...]
    source: str
    successes: int
    trials: int
    probability_mean: float
    interval_95: tuple[float, float]


@dataclass(frozen=True)
class TransferAssessment:
    pattern: tuple[str, ...]
    source: str
    context_similarity: float
    probability_mean: float
    interval_95: tuple[float, float]
    support: int
    eligible: bool
    caveat: str


def _wilson(successes: int, trials: int) -> tuple[float, float]:
    if trials == 0:
        return (0.0, 1.0)
    z = 1.96
    p = successes / trials
    denom = 1 + z * z / trials
    center = (p + z * z / (2 * trials)) / denom
    margin = z * sqrt((p * (1 - p) + z * z / (4 * trials)) / trials) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))


class ProbabilisticPatternMetaobserver:
    """Mine recurring feature patterns and assess cautious context transfer.

    Bayesian estimate uses a Beta(1, 1) prior. Wilson intervals are also
    reported as a transparent frequentist uncertainty summary. Simulations
    never increase observed-outcome support.
    """

    def __init__(self, minimum_support: int = 2,
                 minimum_similarity: float = 0.5) -> None:
        if isinstance(minimum_support, bool) or not isinstance(minimum_support, int) or minimum_support < 2:
            raise ValueError("minimum_support must be an integer of at least 2")
        if (isinstance(minimum_similarity, bool)
                or not isinstance(minimum_similarity, (int, float))
                or not isfinite(float(minimum_similarity))
                or not 0 <= minimum_similarity <= 1):
            raise ValueError("minimum_similarity must be finite and between 0 and 1")
        self.minimum_support = minimum_support
        self.minimum_similarity = minimum_similarity

    def estimate(self, observations: Iterable[PatternObservation]
                 ) -> list[PatternEstimate]:
        groups: dict[tuple[tuple[str, ...], str], list[bool]] = defaultdict(list)
        seen: set[str] = set()
        for item in observations:
            if not isinstance(item, PatternObservation):
                raise ValueError("observations_must_be_PatternObservation_instances")
            if item.observation_id in seen:
                raise ValueError(f"duplicate observation_id: {item.observation_id}")
            seen.add(item.observation_id)
            groups[(tuple(sorted(set(item.pattern))), item.source)].append(item.outcome)

        results = []
        for (pattern, source), outcomes in sorted(groups.items()):
            n = len(outcomes)
            if n < self.minimum_support:
                continue
            successes = sum(outcomes)
            # Beta(1 + successes, 1 + failures) posterior mean.
            mean = (successes + 1) / (n + 2)
            results.append(PatternEstimate(
                pattern=pattern, source=source, successes=successes,
                trials=n, probability_mean=mean,
                interval_95=_wilson(successes, n)))
        return results

    def assess_transfer(self, observations: Iterable[PatternObservation],
                        target_context: Mapping[str, str]
                        ) -> list[TransferAssessment]:
        """Assess similarity to contexts supporting each recurring pattern.

        Similarity is Jaccard overlap over key=value context tokens. This is
        a transparent heuristic, not a learned semantic distance.
        """
        if not isinstance(target_context, Mapping) or any(
            not isinstance(k, str) or not k.strip()
            or not isinstance(v, str) or not v.strip()
            for k, v in target_context.items()
        ):
            raise ValueError("target_context_must_map_nonempty_strings")
        items = list(observations)
        estimates = self.estimate(items)
        by_key: dict[tuple[tuple[str, ...], str], list[PatternObservation]] = defaultdict(list)
        for item in items:
            by_key[(tuple(sorted(set(item.pattern))), item.source)].append(item)

        target = {f"{k}={v}" for k, v in target_context.items()}
        assessments = []
        for estimate in estimates:
            supporting = by_key[(estimate.pattern, estimate.source)]
            similarities = []
            for item in supporting:
                source_context = {f"{k}={v}" for k, v in item.context.items()}
                union = target | source_context
                similarities.append(len(target & source_context) / len(union) if union else 1.0)
            similarity = max(similarities, default=0.0)
            eligible = similarity >= self.minimum_similarity
            assessments.append(TransferAssessment(
                pattern=estimate.pattern, source=estimate.source,
                context_similarity=similarity,
                probability_mean=estimate.probability_mean,
                interval_95=estimate.interval_95, support=estimate.trials,
                eligible=eligible,
                caveat=("Heuristic transfer candidate; validate in target context."
                        if eligible else
                        "Insufficient context similarity; do not transfer estimate.")
            ))
        return sorted(assessments, key=lambda x: (not x.eligible, -x.context_similarity,
                                                   x.pattern, x.source))
