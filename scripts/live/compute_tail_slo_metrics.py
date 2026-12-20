#!/usr/bin/env python3
"""Compute tail latency (p50/p90/p95/p99/p99.9/max) and multi-threshold SLO violations
(200 ms, 500 ms, 1000 ms) from raw requests.csv across all ACCEPT runs.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
LIVE_BASE = ROOT / "results/live_trace_phase"
OUT_DIR = LIVE_BASE / "expansion_r2/analysis"


def bootstrap_ci(values, n_boot: int = 5000, alpha: float = 0.05, seed: int = 0):
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]
    if len(arr) == 0:
        return None, None, None
    if len(arr) == 1:
        v = float(arr[0])
        return v, v, v
    rng = np.random.default_rng(seed)
    means = np.empty(n_boot, dtype=float)
    for i in range(n_boot):
        means[i] = rng.choice(arr, size=len(arr), replace=True).mean()
    lo, hi = np.quantile(means, [alpha / 2.0, 1.0 - alpha / 2.0])
    return float(arr.mean()), float(lo), float(hi)


def process_run(run_dir: Path, campaign: str) -> dict | None:
    sum_path = run_dir / "summary.json"
    req_path = run_dir / "requests.csv"
    if not sum_path.exists() or not req_path.exists():
        return None
    s = json.loads(sum_path.read_text())
    if s.get("decision") != "ACCEPT":
        return None
    duration = float(s.get("intended_replay_duration_s") or 0)
    if duration < 300:
        return None

    req = pd.read_csv(req_path, keep_default_na=False)
    meas = req[req["phase"] == "measurement"].copy()
    if meas.empty:
        return None
    for col in ("planned_s", "dispatch_s", "complete_s", "latency_s", "status"):
        meas[col] = pd.to_numeric(meas[col], errors="coerce")

    n_sched = int(s.get("scheduled_measurement_requests") or len(meas))
    err_str = meas["error"].fillna("").astype(str)
    status_int = meas["status"].fillna(0).astype(int)
    succ_mask = (status_int == 200) & (err_str == "")
    succ = meas[succ_mask]
    lat = succ["latency_s"].dropna().to_numpy(dtype=float)
    sched_lat = (succ["complete_s"] - succ["planned_s"]).dropna().to_numpy(dtype=float)

    def q(arr: np.ndarray, p: float):
        return float(np.quantile(arr, p)) if len(arr) else None

    n_succ = len(lat)
    n_fail = n_sched - n_succ
    b_50 = int((lat <= 0.05).sum()) if n_succ else 0
    b_100 = int((lat <= 0.10).sum()) if n_succ else 0
    b_200 = int((lat <= 0.20).sum()) if n_succ else 0
    b_500 = int((lat <= 0.50).sum()) if n_succ else 0
    b_1000 = int((lat <= 1.00).sum()) if n_succ else 0
    b_2000 = int((lat <= 2.00).sum()) if n_succ else 0
    b_5000 = int((lat <= 5.00).sum()) if n_succ else 0

    rel = run_dir.relative_to(LIVE_BASE / campaign)
    batch = rel.parts[0] if len(rel.parts) >= 1 else ""
    if batch == "batch6_coldstart" and len(rel.parts) >= 2:
        batch = f"{batch}/{rel.parts[1]}"

    return {
        "campaign": campaign,
        "batch": batch,
        "path": str(run_dir.relative_to(LIVE_BASE)),
        "dataset": s.get("dataset"),
        "arm": s.get("arm"),
        "repeat": s.get("repeat"),
        "duration_s": duration,
        "n_sched": n_sched,
        "n_succ": n_succ,
        "error_pct": 100.0 * float(s.get("error_rate") or 0.0),
        "pod_s": s.get("pod_seconds"),
        "rei": s.get("resource_efficiency_index"),
        "p50_s": q(lat, 0.50),
        "p90_s": q(lat, 0.90),
        "p95_s": q(lat, 0.95),
        "p99_s": q(lat, 0.99),
        "p999_s": q(lat, 0.999),
        "max_s": float(lat.max()) if n_succ else None,
        "p95_sched_s": q(sched_lat, 0.95),
        "p99_sched_s": q(sched_lat, 0.99),
        "slo200ms_viol_pct": 100.0 * (n_sched - b_200) / n_sched,
        "slo500ms_viol_pct": 100.0 * (n_sched - b_500) / n_sched,
        "slo1000ms_viol_pct": 100.0 * (n_sched - b_1000) / n_sched,
        "cdf_le_50ms_pct": 100.0 * b_50 / n_sched,
        "cdf_le_100ms_pct": 100.0 * b_100 / n_sched,
        "cdf_le_200ms_pct": 100.0 * b_200 / n_sched,
        "cdf_le_500ms_pct": 100.0 * b_500 / n_sched,
        "cdf_le_1000ms_pct": 100.0 * b_1000 / n_sched,
        "cdf_le_2000ms_pct": 100.0 * b_2000 / n_sched,
        "cdf_le_5000ms_pct": 100.0 * b_5000 / n_sched,
        "failed_pct": 100.0 * n_fail / n_sched,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--roots", nargs="+", default=["revision_campaign", "expansion_v2", "expansion_r2"])
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for campaign in args.roots:
        croot = LIVE_BASE / campaign
        if not croot.exists():
            continue
        for comp in sorted(croot.rglob("COMPLETE")):
            run_dir = comp.parent
            if "smoke" in run_dir.relative_to(croot).parts:
                continue
            r = process_run(run_dir, campaign)
            if r is not None:
                rows.append(r)

    df = pd.DataFrame(rows)
    all_csv = OUT_DIR / "tail_slo_all_runs.csv"
    df.to_csv(all_csv, index=False)
    print(f"Wrote {len(df)} accepted runs to {all_csv.relative_to(ROOT)}")
    print(df.groupby("campaign").size().to_string())

    metrics_cols = [
        "error_pct", "pod_s", "rei", "p50_s", "p90_s", "p95_s", "p99_s", "p999_s",
        "slo200ms_viol_pct", "slo500ms_viol_pct", "slo1000ms_viol_pct",
    ]
    summary_rows = []
    for (campaign, batch, dataset, arm), grp in df.groupby(["campaign", "batch", "dataset", "arm"], sort=True):
        rec = {
            "campaign": campaign,
            "batch": batch,
            "dataset": dataset,
            "arm": arm,
            "n": int(len(grp)),
        }
        for col in metrics_cols:
            m, lo, hi = bootstrap_ci(grp[col].dropna().to_numpy())
            rec[f"{col}_mean"] = m
            rec[f"{col}_ci_lo"] = lo
            rec[f"{col}_ci_hi"] = hi
            rec[f"{col}_sd"] = float(grp[col].std(ddof=1)) if len(grp) > 1 else 0.0
        summary_rows.append(rec)

    sum_df = pd.DataFrame(summary_rows)
    sum_csv = OUT_DIR / "tail_slo_summary_ci.csv"
    sum_df.to_csv(sum_csv, index=False)
    print(f"Wrote {len(sum_df)} group summaries to {sum_csv.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
