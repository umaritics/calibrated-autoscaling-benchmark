from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_runs import analyze

r = analyze(
    Path("results/live_trace_phase/revision_campaign/smoke/seasonal_qos_300s/repeat1/strawman_hpa")
)
keys = [
    "decision",
    "error_rate",
    "pod_seconds",
    "p95_latency_s",
    "resource_efficiency_index",
    "mean_host_load1",
    "min_host_mem_available_frac",
]
print({k: r.get(k) for k in keys})
print("failed_checks", [k for k, v in r["checks"].items() if not v])
