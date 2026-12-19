"""Domain-specific adapters from benchmark reports to Learning Continuum evidence."""
from __future__ import annotations

import hashlib
import json
import math
from typing import Any, Iterable

from .learning_continuum import EvidenceRecord, MetricDirection
from .neogenesis_runtime import EvidenceLevel


def _digest(payload: Any, *, ensure_ascii: bool = False) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=ensure_ascii, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _verified_report(report: dict[str, Any], digest_field: str,
                     *, ensure_ascii: bool = False) -> str:
    if not isinstance(report, dict):
        raise ValueError("report_must_be_object")
    expected = report.get(digest_field)
    if not isinstance(expected, str) or len(expected) != 64:
        raise ValueError("report_digest_missing")
    content = dict(report)
    content.pop(digest_field, None)
    actual = _digest(content, ensure_ascii=ensure_ascii)
    if actual != expected:
        raise ValueError("report_digest_mismatch")
    return expected


def _mean(values: list[float]) -> float:
    if not values:
        raise ValueError("empty_metric_values")
    parsed = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("metric_value_must_be_numeric")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("metric_value_must_be_finite")
        parsed.append(number)
    return sum(parsed) / len(parsed)


def _record(*, record_id: str, module: str, domain: str,
            task_family: str, protocol: str, comparison_group: str,
            metric: str, value: float, unit: str, sample_size: int,
            observed_at: str, artifact_hashes: Iterable[str],
            limitations: tuple[str, ...]) -> EvidenceRecord:
    refs = tuple(f"report_sha256:{value}" for value in artifact_hashes)
    return EvidenceRecord(
        record_id=record_id, module=module, domain=domain,
        task_family=task_family, protocol=protocol,
        comparison_group=comparison_group, metric=metric,
        value=value, unit=unit, direction=MetricDirection.LOWER,
        sample_size=sample_size, evidence_level=EvidenceLevel.VERIFIED,
        scope="synthetic", observed_at=observed_at,
        evidence_refs=refs, limitations=limitations,
    )


def adapt_pacr_v04(report: dict[str, Any], *, observed_at: str) -> tuple[EvidenceRecord, ...]:
    report_hash = _verified_report(report, "report_sha256", ensure_ascii=False)
    if report.get("version") != "CEUNIA-E-PACR-0.4":
        raise ValueError("unsupported_pacr_report_version")
    if report.get("dataset") != "synthetic_nonstationary_stream":
        raise ValueError("unexpected_pacr_dataset")
    if report.get("real_world_predictive_claim") is not False:
        raise ValueError("pacr_report_scope_not_explicitly_synthetic")
    if report.get("all_hash_chains_valid") is not True:
        raise ValueError("pacr_event_ledger_integrity_failed")

    raw = report.get("raw_seed_results")
    if not isinstance(raw, list) or len(raw) < 2:
        raise ValueError("pacr_seed_results_required")
    seeds = [row.get("seed") for row in raw if isinstance(row, dict)]
    if len(seeds) != len(raw) or len(set(seeds)) != len(seeds):
        raise ValueError("pacr_seed_ids_invalid")
    seed_start = report.get("seed_start")
    expected = list(range(seed_start, seed_start + len(raw))) if isinstance(seed_start, int) else []
    if seeds != expected:
        raise ValueError("pacr_seed_sequence_mismatch")

    metric = "mean_log_loss"
    baseline_name = "single_online_logistic"
    model_names = set(raw[0].get("models", {}))
    if baseline_name not in model_names or len(model_names) < 2:
        raise ValueError("pacr_model_set_invalid")
    for row in raw:
        if set(row.get("models", {})) != model_names:
            raise ValueError("pacr_model_set_changed_between_seeds")
        if any(row["models"][name].get("hash_chain_valid") is not True for name in model_names):
            raise ValueError("pacr_seed_ledger_integrity_failed")

    group = f"pacr-v04-seeds-{seeds[0]}-{seeds[-1]}-n{len(seeds)}-obs{report.get('observations_per_seed')}"
    limitations = (
        "Synthetic nonstationary stream with a preconstructed concept reversal.",
        "Confidence intervals quantify seed variation, not external validity.",
        "No real-world predictive superiority is established.",
    )
    records = []
    for model_name in sorted(model_names):
        values = [row["models"][model_name][metric] for row in raw]
        records.append(_record(
            record_id=f"{group}:{model_name}:{metric}",
            module=f"pacr_v04:{model_name}",
            domain="binary_classification",
            task_family="concept_drift_classification",
            protocol="CEUNIA-E-PACR-0.4",
            comparison_group=group,
            metric=metric, value=_mean(values), unit="nats",
            sample_size=len(seeds), observed_at=observed_at,
            artifact_hashes=(report_hash,), limitations=limitations,
        ))
    return tuple(records)


def adapt_potercia_v2_reports(
    reports: Iterable[dict[str, Any]], *, observed_at: str,
) -> tuple[EvidenceRecord, ...]:
    report_list = list(reports)
    if not report_list:
        raise ValueError("potercia_reports_required")

    all_rows: dict[str, list[dict[str, Any]]] = {}
    all_seeds: list[int] = []
    hashes: list[str] = []
    expected_arms: set[str] | None = None
    expected_protocol: tuple[Any, ...] | None = None

    for report in report_list:
        report_hash = _verified_report(report, "result_sha256", ensure_ascii=True)
        protocol = report.get("protocol", {})
        version = protocol.get("version")
        if version not in {"2.0.0-protocol", "2.0.0-independent-replication"}:
            raise ValueError("unsupported_potercia_protocol")
        if protocol.get("future_leakage") is not False:
            raise ValueError("potercia_future_leakage_not_ruled_out")
        if version == "2.0.0-protocol" and protocol.get("hyperparameters_frozen") is not True:
            raise ValueError("potercia_hyperparameters_not_frozen")
        if version == "2.0.0-independent-replication":
            if protocol.get("hyperparameters_tuned_on_replication") is not False:
                raise ValueError("potercia_replication_tuning_not_ruled_out")
            if protocol.get("formulas_weights_windows_and_candidate_logic_changed") is not False:
                raise ValueError("potercia_replication_protocol_changed")

        signature = (
            protocol.get("n"), protocol.get("train_end"),
            protocol.get("validation_end"), protocol.get("oos_start"),
            tuple(protocol.get("arms", (
                "Baseline", "Core", "Core+Potercia",
                "Core+MetaPotercia", "Core+Potercia+MetaPotercia",
            ))),
        )
        if expected_protocol is None:
            expected_protocol = signature
        elif signature != expected_protocol:
            raise ValueError("potercia_protocol_mismatch_between_reports")

        seeds = protocol.get("seeds")
        if not isinstance(seeds, list) or len(seeds) < 2:
            raise ValueError("potercia_seed_list_required")
        if any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seeds):
            raise ValueError("potercia_seed_ids_invalid")
        if len(set(seeds)) != len(seeds):
            raise ValueError("potercia_seed_ids_duplicated")
        if set(seeds).intersection(all_seeds):
            raise ValueError("potercia_seed_sets_overlap")

        per_seed = report.get("per_seed")
        if not isinstance(per_seed, dict):
            raise ValueError("potercia_per_seed_results_required")
        arms = set(per_seed)
        if expected_arms is None:
            expected_arms = arms
        elif arms != expected_arms:
            raise ValueError("potercia_arm_set_changed_between_reports")

        for arm, rows in per_seed.items():
            if not isinstance(rows, list) or len(rows) != len(seeds):
                raise ValueError("potercia_arm_seed_count_mismatch")
            row_seeds = [row.get("seed") for row in rows]
            if row_seeds != seeds:
                raise ValueError("potercia_arm_seed_order_mismatch")
            for row in rows:
                for metric in ("mae", "mse"):
                    value = row.get(metric)
                    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                        raise ValueError(f"potercia_invalid_{metric}")
            all_rows.setdefault(arm, []).extend(rows)

        all_seeds.extend(seeds)
        hashes.append(report_hash)

    if len(all_seeds) != len(set(all_seeds)):
        raise ValueError("potercia_seed_sets_overlap")
    sorted_seeds = sorted(all_seeds)
    if sorted_seeds != list(range(sorted_seeds[0], sorted_seeds[-1] + 1)):
        raise ValueError("potercia_pooled_seed_range_has_gaps")

    group = f"potercia-v2-seeds-{sorted_seeds[0]}-{sorted_seeds[-1]}-n{len(sorted_seeds)}"
    n = len(sorted_seeds)
    limitations = (
        "Synthetic time-series generator only; no real-world predictive claim.",
        "Pooled reports use disjoint seeds and a frozen, matching protocol.",
        "Normal-approximation intervals are not recomputed by this adapter.",
        "The adapter reports descriptive per-seed means; inferential claims remain in the source reports.",
    )
    records = []
    for arm in sorted(all_rows):
        for metric, unit in (("mae", "series_units"), ("mse", "series_units_squared")):
            values = [row[metric] for row in all_rows[arm]]
            records.append(_record(
                record_id=f"{group}:{arm}:{metric}",
                module=f"potercia_v2:{arm}",
                domain="time_series_forecasting",
                task_family="online_candidate_selection",
                protocol="CEUNIA-POTERCIA-V2-PAIRED",
                comparison_group=group,
                metric=metric, value=_mean(values), unit=unit,
                sample_size=n, observed_at=observed_at,
                artifact_hashes=hashes, limitations=limitations,
            ))
    return tuple(records)


def adapt_meta_learning_exp001(
    report: dict[str, Any], *, observed_at: str,
) -> tuple[EvidenceRecord, ...]:
    """Normalize TEST and unseen-family TRANSFER results as separate families."""
    report_hash = _verified_report(report, "report_sha256", ensure_ascii=True)
    if report.get("experiment") != "CEUNIA_METALEARNING_SYNTHETIC_REHEARSAL_V2":
        raise ValueError("unsupported_meta_learning_experiment")
    if report.get("status") != "synthetic_mechanics_rehearsal_not_efficacy_evidence":
        raise ValueError("meta_learning_scope_not_explicitly_synthetic")

    seeds = report.get("seeds")
    per_seed = report.get("per_seed")
    summary = report.get("summary")
    if not isinstance(seeds, list) or len(seeds) < 2 or len(set(seeds)) != len(seeds):
        raise ValueError("meta_learning_seed_list_invalid")
    if not isinstance(per_seed, dict) or set(per_seed) != {str(seed) for seed in seeds}:
        raise ValueError("meta_learning_per_seed_set_mismatch")
    if not isinstance(summary, dict):
        raise ValueError("meta_learning_summary_required")

    arms = set(summary)
    if "fixed" not in arms or len(arms) < 2 or any(set(per_seed[str(seed)]) != arms for seed in seeds):
        raise ValueError("meta_learning_arm_set_invalid")

    group_base = f"meta-learning-exp001-seeds-{min(seeds)}-{max(seeds)}-n{len(seeds)}"
    limitations = (
        "Synthetic task outcomes only; no human participants or deployed AI.",
        "The transfer family is unseen and uses fallback behavior; this is not proof of generalization.",
        "The adapter preserves TEST and TRANSFER as separate evaluation families.",
        "No real-world learning efficacy or causal superiority is established.",
    )
    records = []
    for split, field, family in (
        ("test", "test_mean_loss", "strategy_selection_test"),
        ("transfer", "transfer_mean_loss", "strategy_selection_transfer"),
    ):
        for arm in sorted(arms):
            values = [per_seed[str(seed)][arm][field] for seed in seeds]
            mean = _mean(values)
            summary_mean = summary[arm].get(f"mean_{split}_loss")
            if isinstance(summary_mean, bool) or not isinstance(summary_mean, (int, float)):
                raise ValueError("meta_learning_summary_metric_missing")
            if not math.isclose(mean, float(summary_mean), rel_tol=1e-10, abs_tol=1e-12):
                raise ValueError("meta_learning_summary_per_seed_mismatch")
            if summary[arm].get("n_seeds") != len(seeds):
                raise ValueError("meta_learning_summary_seed_count_mismatch")
            group = f"{group_base}:{split}"
            records.append(_record(
                record_id=f"{group}:{arm}:mean_loss",
                module=f"meta_learning_exp001:{arm}",
                domain="meta_learning_policy_selection",
                task_family=family,
                protocol="CEUNIA_METALEARNING_SYNTHETIC_REHEARSAL_V2",
                comparison_group=group,
                metric="mean_loss", value=mean, unit="loss_units",
                sample_size=len(seeds), observed_at=observed_at,
                artifact_hashes=(report_hash,), limitations=limitations,
            ))
    return tuple(records)
