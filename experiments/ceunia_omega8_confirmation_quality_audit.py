"""CEUNIA Ω8 synthetic confirmation-quality audit. No real-world data/actions."""
from __future__ import annotations
import json, random
from statistics import mean

SEEDS = list(range(20))
SCENARIOS = {
    "stable": {"change_at": None, "kind": "stable"},
    "single_spike": {"change_at": 10, "kind": "spike"},
    "persistent_drift": {"change_at": 10, "kind": "persistent"},
    "transient_drift": {"change_at": 10, "kind": "transient"},
    "recovery": {"change_at": 10, "kind": "recover"},
}
N = 60
WINDOW = 5
THRESHOLD = 0.6

def generate(seed, scenario):
    rng = random.Random(seed)
    values = []
    for t in range(N):
        base = 1.0 + rng.gauss(0, 0.12)
        if scenario == "single_spike" and t == 10:
            base += 2.0
        elif scenario == "persistent_drift" and t >= 10:
            base += 1.0
        elif scenario == "transient_drift" and 10 <= t < 16:
            base += 1.0
        elif scenario == "recovery" and 10 <= t < 25:
            base += 1.0
        values.append(max(0.0, base))
    return values

def detect(values):
    signals = []
    for t in range(WINDOW*2-1, len(values)):
        ref = mean(values[t-2*WINDOW+1:t-WINDOW+1])
        cur = mean(values[t-WINDOW+1:t+1])
        signals.append((t, cur-ref >= THRESHOLD))
    return signals

def evaluate(policy, signals, scenario):
    confirmed = None
    first_detection = next((t for t,flag in signals if flag), None)
    if policy == "naive_consecutive":
        run = 0
        for t,flag in signals:
            run = run+1 if flag else 0
            if run >= 2:
                confirmed=t; break
    elif policy == "time_separated":
        last_positive = None
        for t,flag in signals:
            if not flag: last_positive=None; continue
            if last_positive is None: last_positive=t
            elif t-last_positive >= 3:
                confirmed=t; break
    elif policy == "nonoverlap_windows":
        first = None
        for t,flag in signals:
            if not flag: first=None; continue
            if first is None: first=t
            elif t-first >= WINDOW:
                confirmed=t; break
    truth = scenario in ("persistent_drift",) or scenario=="recovery" and confirmed is not None and confirmed < 25
    false_confirm = confirmed is not None and not truth
    detection_delay = (confirmed-10) if confirmed is not None and truth else None
    wait_cost = (confirmed-first_detection) if confirmed is not None and first_detection is not None else None
    return {"confirmed":confirmed is not None, "false_confirmation":false_confirm,
            "detection_delay":detection_delay, "wait_cost":wait_cost,
            "first_detection":first_detection}

def build_report():
    policies=("naive_consecutive","time_separated","nonoverlap_windows")
    rows=[]
    for scenario in SCENARIOS:
        for policy in policies:
            results=[evaluate(policy,detect(generate(seed,scenario)),scenario) for seed in SEEDS]
            rows.append({"scenario":scenario,"policy":policy,"runs":len(results),
                "confirmation_rate":mean(r["confirmed"] for r in results),
                "false_confirmation_rate":mean(r["false_confirmation"] for r in results),
                "mean_detection_delay":mean([r["detection_delay"] for r in results if r["detection_delay"] is not None]) if any(r["detection_delay"] is not None for r in results) else None,
                "mean_wait_cost":mean([r["wait_cost"] for r in results if r["wait_cost"] is not None]) if any(r["wait_cost"] is not None for r in results) else None})
    report={"audit":"CEUNIA_OMEGA8_SYNTHETIC_CONFIRMATION_QUALITY","seed_count":len(SEEDS),
        "samples_per_scenario":N,"window_size":WINDOW,"threshold":THRESHOLD,
        "policies":list(policies),"results":rows,
        "limitations":["synthetic only","thresholds are exploratory","overlapping-window detections are dependent",
          "not calibrated to real data","no action, model update, permission, or autonomy changes"]}
    return report


def main():
    print(json.dumps(build_report(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

