#!/usr/bin/env python3
"""Analyze all 151 expansion_v2 runs using analyze_runs.py (15-check integrity gate)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "results/live_trace_phase/expansion_v2"
OUT = BASE / "analysis"
sys.path.insert(0, str(ROOT / "scripts/live"))
from analyze_runs import analyze


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for complete_flag in sorted(BASE.rglob("COMPLETE")):
        run_dir = complete_flag.parent
        summary_path = run_dir / "summary.json"
        if not summary_path.exists() or "linear_" in run_dir.name:
            data = analyze(run_dir)
        else:
            data = json.loads(summary_path.read_text())
        rel = run_dir.relative_to(BASE)
        batch = rel.parts[0] if len(rel.parts) >= 1 else ""
        rows.append(
            {
                "batch": batch,
                "dataset": data.get("dataset"),
                "arm": data.get("arm"),
                "repeat": data.get("repeat"),
                "decision": data.get("decision"),
                "reject_reasons": ";".join(data.get("reject_reasons") or []),
                "inconclusive_reasons": ";".join(data.get("inconclusive_reasons") or []),
                "error_pct": 100.0 * float(data.get("error_rate") or 0.0),
                "p95_s": data.get("p95_latency_s"),
                "slo500_pct": 100.0 * float(data.get("slo500ms_violation_rate") or 0.0),
                "pod_s": data.get("pod_seconds"),
                "mean_ready": data.get("mean_ready"),
                "rei": data.get("resource_efficiency_index"),
                "hot": data.get("cpu_hot_sample_fraction"),
                "host_load1": data.get("mean_host_load1"),
            }
        )

    df = pd.DataFrame(rows)
    df.to_csv(OUT / "expansion_v2_all_runs.csv", index=False)

    print("=== INTEGRITY GATE DISPOSITIONS ===")
    print(df.groupby(["batch", "decision"]).size().to_string())
    non_accept = df[df["decision"] != "ACCEPT"]
    if not non_accept.empty:
        print("\n=== NON-ACCEPT RUNS ===")
        print(non_accept[["batch", "dataset", "arm", "repeat", "decision", "reject_reasons", "inconclusive_reasons"]].to_string(index=False))

    acc = df[df["decision"] == "ACCEPT"].copy()
    grp = (
        acc.groupby(["batch", "dataset", "arm"], as_index=False)
        .agg(
            n=("repeat", "count"),
            err_mean=("error_pct", "mean"),
            err_sd=("error_pct", "std"),
            p95_mean=("p95_s", "mean"),
            pod_s_mean=("pod_s", "mean"),
            pod_s_sd=("pod_s", "std"),
            rei_mean=("rei", "mean"),
            hot_mean=("hot", "mean"),
        )
    )
    grp.to_csv(OUT / "expansion_v2_summary.csv", index=False)
    print("\n=== ACCEPTED SUMMARY BY BATCH / DATASET / ARM ===")
    print(grp.to_string(index=False))


if __name__ == "__main__":
    main()
