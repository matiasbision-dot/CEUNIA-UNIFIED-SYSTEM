"""Synthetic-only rehearsal for CEUNIA Meta-MAA Omega3."""
import json
from datetime import datetime,timedelta,timezone
from pathlib import Path
from ceunia.drift_monitor import DriftPolicy,ForecastDriftMonitor
monitor=ForecastDriftMonitor(policy=DriftPolicy(window_size=5,min_relative_increase=.5,min_absolute_increase=100))
start=datetime(2026,12,1,tzinfo=timezone.utc)
values=[20,22,19,21,20,24,23,22,25,21,180,210,190,230,205]
results=[]
for i,error in enumerate(values):
    results.append(monitor.add_settled({"forecast_id":f"synthetic-{i+1:02d}",
        "observed_at":(start+timedelta(minutes=i)).isoformat(),"absolute_error":error,"baseline_absolute_error":error+15}))
report={"schema":"CEUNIA-OMEGA11-DRIFT-MONITOR-DEMO-1.0",
    "evidence_status":"SYNTHETIC_ONLY_NOT_REAL_ENVIRONMENT_EVIDENCE","real_environment_connected":False,
    "human_pilot_authorized":False,"model_updated":False,"actions_executed":False,
    "observations":len(values),"final_assessment":results[-1],"history_is_bounded":monitor.history_size==10}
Path("/tmp/ceunia_omega11_drift_monitor_synthetic_report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
print(json.dumps(report,indent=2,sort_keys=True))
