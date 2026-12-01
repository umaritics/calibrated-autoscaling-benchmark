import csv
from pathlib import Path

p = Path("results/live_trace_phase/revision_campaign/analysis/summary_ci.csv")
rows = list(csv.DictReader(p.open()))
for r in rows:
    if r["dataset"] in ("seasonal_qos_300s", "burst_qos_300s") or r["dataset"].startswith(
        "seasonal_sweep"
    ):
        err = float(r["error_rate_mean"]) * 100
        print(
            f"{r['dataset']:28} {r['arm']:28} n={r['n']} "
            f"err={err:5.2f} pods={float(r['pod_seconds_mean']):7.1f} "
            f"REI={float(r['resource_efficiency_index_mean']):.3f} "
            f"cost={float(r['pod_seconds_per_success_mean']):.4f}"
        )
