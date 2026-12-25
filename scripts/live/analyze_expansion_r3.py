#!/usr/bin/env python3
"""Post-completion analyzer for Campaign R3 (expansion_r3):
- Validates every COMPLETE R3 run via analyze_runs.py
- Computes tail/SLO metrics (p95/p99/p99.9 + 200/500/1000ms SLO) & allocated/ready pod-s
- Outputs:
    r3_uncapped_burst_hpa.csv
    r3_floor_sweep_and_highpeak.csv
    r3_hw_gridtuned.csv
    timeseries_seasonal_rep1.csv
    timeseries_burst_rep1.csv
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
LIVE_BASE = ROOT / "results/live_trace_phase"
R3_BASE = LIVE_BASE / "expansion_r3"
OUT_DIR = R3_BASE / "analysis"
sys.path.insert(0, str(ROOT / "scripts/live"))
from analyze_runs import analyze
from r3_task0_audit import bootstrap_ci, parse_pod_integrals
from compute_tail_slo_metrics import process_run


def ensure_r3_analyzed() -> None:
    for comp in sorted(R3_BASE.rglob("COMPLETE")):
        run_dir = comp.parent
        if "smoke" in run_dir.relative_to(R3_BASE).parts:
            continue
        if not (run_dir / "summary.json").exists():
            analyze(run_dir)


def collect_r3_rows() -> pd.DataFrame:
    rows = []
    for comp in sorted(R3_BASE.rglob("COMPLETE")):
        run_dir = comp.parent
        rel_parts = run_dir.relative_to(R3_BASE).parts
        if "smoke" in rel_parts:
            continue
        tail = process_run(run_dir, "expansion_r3")
        if tail is None:
            continue
        s = json.loads((run_dir / "summary.json").read_text())
        meta = json.loads((run_dir / "metadata.json").read_text()) if (run_dir / "metadata.json").exists() else {}
        warmup = float(meta.get("warmup", 120))
        dur = float(tail["duration_s"])
        rd_s, al_s, ds_s = parse_pod_integrals(run_dir / "metrics.jsonl", warmup, dur)
        err_rate = float(s.get("error_rate") or 0.0)
        mean_al = (al_s / dur) if (al_s is not None and dur > 0) else None
        rei_alloc = ((1.0 - err_rate) / mean_al) if (mean_al and mean_al > 0) else None

        tail["hot_frac"] = s.get("cpu_hot_sample_fraction")
        tail["allocated_pod_s"] = al_s
        tail["desired_pod_s"] = ds_s
        tail["rei_alloc"] = rei_alloc
        tail["static_replicas"] = s.get("static_replicas")
        rows.append(tail)
    return pd.DataFrame(rows)


def agg_group(df: pd.DataFrame, group_cols: list[str], out_csv: Path) -> None:
    if df.empty:
        return
    metrics = [
        "error_pct", "pod_s", "allocated_pod_s", "desired_pod_s", "rei", "rei_alloc",
        "hot_frac", "p95_s", "p99_s", "p999_s",
        "slo200ms_viol_pct", "slo500ms_viol_pct", "slo1000ms_viol_pct",
    ]
    out_rows = []
    for keys, g in df.groupby(group_cols, sort=True):
        if not isinstance(keys, tuple):
            keys = (keys,)
        rec = dict(zip(group_cols, keys))
        rec["n"] = int(len(g))
        for m in metrics:
            mean, lo, hi = bootstrap_ci(g[m].dropna().to_numpy())
            rec[f"{m}_mean"] = mean
            rec[f"{m}_ci_lo"] = lo
            rec[f"{m}_ci_hi"] = hi
        out_rows.append(rec)
    pd.DataFrame(out_rows).to_csv(out_csv, index=False)


def export_timeseries(dataset: str, out_csv: Path) -> None:
    """Export 5s-aligned trajectory for repeat=1 across representative arms."""
    arms = [
        "strawman_hpa",
        "calibrated_hpa",
        "hpa_target70_uncapped_down300",
        "holtwinters",
        "holtwinters_tuned",
        "holtwinters_gridtuned",
        "hpa_tuned_min5",
        "linear_70",
    ]
    trace_path = ROOT / f"data/live_traces/{dataset}.csv"
    trace_df = pd.read_csv(trace_path) if trace_path.exists() else None

    all_rows = []
    for arm in arms:
        # Locate repeat1 across revision_campaign, expansion_v2, expansion_r3
        candidates = list(LIVE_BASE.rglob(f"{dataset}/repeat1/{arm}/COMPLETE"))
        candidates = [c.parent for c in candidates if "smoke" not in c.parts and "batch6_coldstart" not in c.parts and "batch3_var_coldstart" not in c.parts]
        if not candidates:
            continue
        run_dir = sorted(candidates)[0]
        meta = json.loads((run_dir / "metadata.json").read_text()) if (run_dir / "metadata.json").exists() else {}
        warmup = float(meta.get("warmup", 120))
        dur = float(meta.get("duration", 300))

        # Parse metrics.jsonl
        m_rows = []
        for line in (run_dir / "metrics.jsonl").read_text().splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            items = rec.get("objects", {}).get("items", [])
            dep = next((x for x in items if x.get("kind") == "Deployment"), None)
            if dep is None:
                continue
            t_meas = float(rec["elapsed_seconds"]) - warmup
            if -5.0 <= t_meas <= dur + 5.0:
                m_rows.append({
                    "t_s": round(t_meas, 2),
                    "ready": int(dep.get("status", {}).get("readyReplicas") or 0),
                    "allocated": int(dep.get("status", {}).get("replicas") or 0),
                    "desired": int(dep.get("spec", {}).get("replicas") or 0),
                })

        # Bin errors per 5s from requests.csv
        req = pd.read_csv(run_dir / "requests.csv", keep_default_na=False)
        meas = req[req["phase"] == "measurement"].copy()
        meas["t_meas"] = pd.to_numeric(meas["planned_s"], errors="coerce") - warmup
        meas["bin_5s"] = (np.floor(meas["t_meas"] / 5.0) * 5.0).astype(int)
        err_str = meas["error"].fillna("").astype(str)
        st = pd.to_numeric(meas["status"], errors="coerce").fillna(0).astype(int)
        meas["is_err"] = ~((st == 200) & (err_str == ""))
        err_by_bin = meas.groupby("bin_5s")["is_err"].sum().to_dict()

        for mr in m_rows:
            b = int(round(mr["t_s"] / 5.0) * 5)
            if not (0 <= b < dur):
                continue
            rps = None
            if trace_df is not None:
                idx = min(len(trace_df) - 1, max(0, b // 10))
                rps = float(trace_df.iloc[idx]["target_rps"])
            all_rows.append({
                "dataset": dataset,
                "arm": arm,
                "t_s": mr["t_s"],
                "bin_5s": b,
                "rps": rps,
                "ready": mr["ready"],
                "allocated": mr["allocated"],
                "desired": mr["desired"],
                "errors_5s": int(err_by_bin.get(b, 0)),
            })

    pd.DataFrame(all_rows).to_csv(out_csv, index=False)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ensure_r3_analyzed()
    df = collect_r3_rows()
    df.to_csv(OUT_DIR / "r3_all_runs.csv", index=False)
    print(f"Analyzed {len(df)} accepted R3 runs.")

    agg_group(df[df["batch"] == "task1_uncapped_hpa"], ["dataset", "arm"], OUT_DIR / "r3_uncapped_burst_hpa.csv")
    agg_group(df[df["batch"] == "task2a_floor_highpeak"], ["dataset", "arm", "static_replicas"], OUT_DIR / "r3_floor_sweep_and_highpeak.csv")
    agg_group(df[df["batch"] == "task2b_hw_gridtuned"], ["dataset", "arm"], OUT_DIR / "r3_hw_gridtuned.csv")

    export_timeseries("seasonal_qos_300s", OUT_DIR / "timeseries_seasonal_rep1.csv")
    export_timeseries("burst_qos_300s", OUT_DIR / "timeseries_burst_rep1.csv")
    print(f"R3 analysis outputs written to {OUT_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
