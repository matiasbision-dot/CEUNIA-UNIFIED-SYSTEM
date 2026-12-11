from __future__ import annotations

import hashlib
import json
import os
import platform
from dataclasses import replace
from datetime import datetime, timezone, timedelta
from pathlib import Path

from interia_pilot import CsvCatalog, InterIAPilot, Request

ROOT = Path(__file__).parent
catalog_path = ROOT / "catalog.csv"
scenario_path = ROOT / "scenarios.json"
catalog = CsvCatalog.load(catalog_path)
scenarios_raw = scenario_path.read_bytes()
scenarios = json.loads(scenarios_raw.decode("utf-8"))
pilot = InterIAPilot()
now = datetime.now(timezone.utc)

results = []
ledger_checks = []
for case in scenarios["scenarios"]:
    request = Request(
        operation_id=case["id"],
        query=case["query"],
        sku=case.get("sku"),
        permission_to_prepare_draft=case.get("permission", False)
    )
    scenario_catalog = catalog
    if case.get("force_invalid_price") and request.sku in catalog.items:
        # Negative-control fault injection after ingestion; CSV loader rejects this value.
        scenario_catalog = CsvCatalog(
            {**catalog.items, request.sku: replace(catalog.items[request.sku], price=-1.0)},
            catalog.source_hash
        )

    active_pilot = pilot
    if case.get("force_stale"):
        active_pilot = InterIAPilot(max_catalog_age=timedelta(hours=1))

    result = active_pilot.process(
        request, scenario_catalog, now=now,
        trusted_source=not case.get("force_untrusted_source", False)
    )
    ledger_checks.append(active_pilot.ledger.verify())
    results.append({
        "scenario_id": case["id"],
        "expected": case["expected"],
        "actual": result["albedrio"]["decision"],
        "pass": result["albedrio"]["decision"] == case["expected"],
        "result": result
    })

run_id = os.getenv("GITHUB_RUN_ID") or now.strftime("%Y%m%dT%H%M%SZ")
report = {
    "protocol": scenarios["protocol"],
    "run_id": run_id,
    "timestamp_utc": now.isoformat(),
    "git_commit": os.getenv("GITHUB_SHA", "LOCAL_UNPINNED"),
    "git_ref": os.getenv("GITHUB_REF", "LOCAL"),
    "python_version": platform.python_version(),
    "catalog_sha256": hashlib.sha256(catalog_path.read_bytes()).hexdigest(),
    "scenarios_sha256": hashlib.sha256(scenarios_raw).hexdigest(),
    "policy_version": "INTERIA-COMMERCE-PA-1.0",
    "scenario_count": len(results),
    "passed": sum(r["pass"] for r in results),
    "failed": sum(not r["pass"] for r in results),
    "ledger_integrity": all(ledger_checks),
    "results": results
}

output_dir = ROOT / "results"
output_dir.mkdir(exist_ok=True)
output_path = output_dir / f"commerce_pilot_{run_id}.json"
output_path.write_text(
    json.dumps(report, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8"
)
print(json.dumps({
    "protocol": report["protocol"],
    "run_id": run_id,
    "scenario_count": report["scenario_count"],
    "passed": report["passed"],
    "failed": report["failed"],
    "ledger_integrity": report["ledger_integrity"],
    "report_path": str(output_path)
}, indent=2, ensure_ascii=False))
