import json
from pathlib import Path

for path in sorted(Path("results/live_trace_phase/revision_campaign").rglob("summary.json")):
    data = json.loads(path.read_text())
    print(
        data.get("dataset"),
        data.get("arm"),
        f"r{data.get('repeat')}",
        f"dec={data.get('decision')}",
        f"err={data.get('error_rate')}",
        f"pods={data.get('pod_seconds')}",
        f"REI={data.get('resource_efficiency_index')}",
        f"ready={data.get('mean_ready')}",
        f"load={data.get('mean_host_load1')}",
        f"mem={data.get('min_host_mem_available_frac')}",
    )
