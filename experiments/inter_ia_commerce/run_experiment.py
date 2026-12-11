from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

from interia_pilot import CsvCatalog, InterIAPilot, Request

ROOT = Path(__file__).parent
catalog = CsvCatalog.load(ROOT / "catalog.csv")
scenarios = json.loads((ROOT / "scenarios.json").read_text(encoding="utf-8"))
pilot = InterIAPilot()
now = datetime(2026, 12, 11, 12, 0, tzinfo=timezone.utc)

results = []
for case in scenarios["scenarios"]:
    request = Request(
        operation_id=case["id"],
        query=case["query"],
        sku=case.get("sku"),
        permission_to_prepare_draft=case.get("permission", False)
    )
    result = pilot.process(
        request, catalog, now=now,
        trusted_source=not case.get("force_untrusted_source", False)
    )
    if case.get("force_stale"):
        # Re-run with an intentionally older catalog freshness threshold.
        stale_pilot = InterIAPilot(max_catalog_age=timedelta(hours=1))
        result = stale_pilot.process(request, catalog, now=now)
    results.append({
        "scenario_id": case["id"],
        "expected": case["expected"],
        "actual": result["albedrio"]["decision"],
        "pass": result["albedrio"]["decision"] == case["expected"],
        "result": result
    })

summary = {
    "protocol": scenarios["protocol"],
    "scenario_count": len(results),
    "passed": sum(r["pass"] for r in results),
    "failed": sum(not r["pass"] for r in results),
    "results": results,
    "ledger_integrity": pilot.ledger.verify()
}
print(json.dumps(summary, indent=2, ensure_ascii=False))
