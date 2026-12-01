import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path("results/live_trace_phase/revision_campaign")


def main():
    groups = defaultdict(list)
    for summary in ROOT.rglob("summary.json"):
        text = str(summary).replace("\\", "/")
        if "/A_core_qos/" not in text and "/B_ablation/" not in text and "/C_static_equal/" not in text and "/D_load_sweep/" not in text:
            continue
        data = json.loads(summary.read_text())
        if data.get("decision") != "ACCEPT":
            continue
        if float(data.get("duration") or 0) < 300:
            continue
        phase = "A" if "/A_core_qos/" in text else "B" if "/B_ablation/" in text else "C" if "/C_static_equal/" in text else "D"
        key = (phase, data["dataset"], data["arm"])
        groups[key].append(data)

    for (phase, dataset, arm), rows in sorted(groups.items()):
        err = np.mean([r["error_rate"] for r in rows]) * 100
        pods = np.mean([r["pod_seconds"] for r in rows])
        rei = np.mean([r["resource_efficiency_index"] for r in rows])
        cost = np.mean([r["pod_seconds_per_success"] for r in rows])
        print(
            f"{phase} {dataset:24} {arm:26} n={len(rows)} "
            f"err={err:5.2f} pods={pods:7.1f} REI={rei:.3f} cost={cost:.4f}"
        )


if __name__ == "__main__":
    main()
