#!/usr/bin/env python3
"""Unified corpus analyzer across revision_campaign, expansion_v2, expansion_r2, expansion_r3, and expansion_r4.
Computes Ready/Allocated/Desired pod-seconds, SLO-gated REI (epsilon <= 1%), HTTP-200 tails,
scheduled-request SLO violations, [0, 120s] sub-window integrals, and reconciled sweeps/multi-pattern groups.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
LIVE_BASE = ROOT / "results/live_trace_phase"
OUT_DIR = LIVE_BASE / "expansion_r4/analysis"

sys.path.insert(0, str(ROOT / "scripts/live"))
from analyze_runs import analyze
from r3_task0_audit import bootstrap_ci, parse_pod_integrals


def first_120s_metrics(run_dir: Path, warmup: float, dur: float) -> tuple[float | None, float | None, float | None]:
    if dur < 300:
        return None, None, None
    rd120, al120, _ = parse_pod_integrals(run_dir / "metrics.jsonl", warmup, 120.0)
    req_path = run_dir / "requests.csv"
    if not req_path.exists():
        return rd120, al120, None
    req = pd.read_csv(req_path, keep_default_na=False)
    meas = req[req["phase"] == "measurement"].copy()
    meas["planned_s"] = pd.to_numeric(meas["planned_s"], errors="coerce")
    sub = meas[(meas["planned_s"] >= warmup) & (meas["planned_s"] < warmup + 120.0)]
    if sub.empty:
        return rd120, al120, None
    st = pd.to_numeric(sub["status"], errors="coerce").fillna(0).astype(int)
    err = sub["error"].fillna("").astype(str)
    succ = ((st == 200) & (err == "")).sum()
    err_pct_120 = 100.0 * (len(sub) - succ) / len(sub)
    return rd120, al120, err_pct_120


def process_any_run(run_dir: Path, campaign: str) -> dict | None:
    sum_path = run_dir / "summary.json"
    req_path = run_dir / "requests.csv"
    met_path = run_dir / "metrics.jsonl"
    if not req_path.exists() or not met_path.exists():
        return None
    if not sum_path.exists():
        analyze(run_dir)
    s = json.loads(sum_path.read_text())
    if s.get("decision") != "ACCEPT":
        return None

    dur = float(s.get("intended_replay_duration_s") or 0)
    if dur < 120:
        return None

    meta_path = run_dir / "metadata.json"
    warmup = float(json.loads(meta_path.read_text()).get("warmup", 120)) if meta_path.exists() else 120.0

    req = pd.read_csv(req_path, keep_default_na=False)
    meas = req[req["phase"] == "measurement"].copy()
    if meas.empty:
        return None
    for col in ("planned_s", "dispatch_s", "complete_s", "latency_s", "status"):
        meas[col] = pd.to_numeric(meas[col], errors="coerce")

    n_sched = int(s.get("scheduled_measurement_requests") or len(meas))
    err_str = meas["error"].fillna("").astype(str)
    status_int = meas["status"].fillna(0).astype(int)
    succ = meas[(status_int == 200) & (err_str == "")]
    lat = succ["latency_s"].dropna().to_numpy(dtype=float)

    def q(arr: np.ndarray, p: float):
        return float(np.quantile(arr, p)) if len(arr) else None

    n_succ = len(lat)
    n_drop = n_sched - n_succ
    b_200 = int((lat <= 0.20).sum()) if n_succ else 0
    b_500 = int((lat <= 0.50).sum()) if n_succ else 0
    b_1000 = int((lat <= 1.00).sum()) if n_succ else 0

    rd_s, al_s, ds_s = parse_pod_integrals(met_path, warmup, dur)
    err_rate = float(s.get("error_rate") or 0.0)
    err_pct = 100.0 * err_rate
    mean_rd = (rd_s / dur) if (rd_s is not None and dur > 0) else None
    mean_al = (al_s / dur) if (al_s is not None and dur > 0) else None

    rei_ready = ((1.0 - err_rate) / mean_rd) if (mean_rd and mean_rd > 0) else None
    rei_alloc = ((1.0 - err_rate) / mean_al) if (mean_al and mean_al > 0) else None
    rei_1pct_ready = rei_ready if err_pct <= 1.0 else None
    rei_1pct_alloc = rei_alloc if err_pct <= 1.0 else None

    cost_succ_ready = (rd_s / n_succ) if (rd_s is not None and n_succ > 0) else None
    cost_succ_alloc = (al_s / n_succ) if (al_s is not None and n_succ > 0) else None

    rel = run_dir.relative_to(LIVE_BASE / campaign)
    batch = rel.parts[0] if len(rel.parts) >= 1 else ""
    if batch in ("batch6_coldstart", "batch3_var_coldstart") and len(rel.parts) >= 2:
        batch = f"{batch}/{rel.parts[1]}"
    if batch == "task2a_floor_highpeak" and len(rel.parts) >= 2 and rel.parts[1].startswith("static_"):
        batch = f"{batch}/{rel.parts[1]}"

    rd120, al120, err120 = (None, None, None)
    if campaign == "revision_campaign" and batch == "A_core_qos":
        rd120, al120, err120 = first_120s_metrics(run_dir, warmup, dur)

    return {
        "campaign": campaign,
        "batch": batch,
        "path": str(run_dir.relative_to(LIVE_BASE)),
        "dataset": s.get("dataset"),
        "arm": s.get("arm"),
        "static_replicas": s.get("static_replicas"),
        "repeat": s.get("repeat"),
        "warmup_s": warmup,
        "duration_s": dur,
        "n_sched": n_sched,
        "n_succ": n_succ,
        "n_drop": n_drop,
        "error_pct": err_pct,
        "ready_pod_s": rd_s,
        "allocated_pod_s": al_s,
        "desired_pod_s": ds_s,
        "unready_overhead_pod_s": (al_s - rd_s) if (al_s is not None and rd_s is not None) else None,
        "cost_per_succ_ready": cost_succ_ready,
        "cost_per_succ_alloc": cost_succ_alloc,
        "rei_ready": rei_ready,
        "rei_alloc": rei_alloc,
        "rei_1pct_ready": rei_1pct_ready,
        "rei_1pct_alloc": rei_1pct_alloc,
        "http200_p95_s": q(lat, 0.95),
        "http200_p99_s": q(lat, 0.99),
        "http200_p999_s": q(lat, 0.999),
        "sched_slo200ms_viol_pct": 100.0 * (n_sched - b_200) / n_sched,
        "sched_slo500ms_viol_pct": 100.0 * (n_sched - b_500) / n_sched,
        "sched_slo1000ms_viol_pct": 100.0 * (n_sched - b_1000) / n_sched,
        "hot_frac": s.get("cpu_hot_sample_fraction"),
        "ready_pod_s_first120": rd120,
        "alloc_pod_s_first120": al120,
        "err_pct_first120": err120,
    }


def agg_df(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    metrics = [
        "error_pct", "n_drop", "ready_pod_s", "allocated_pod_s", "desired_pod_s",
        "unready_overhead_pod_s", "cost_per_succ_ready", "cost_per_succ_alloc",
        "rei_ready", "rei_alloc", "rei_1pct_ready", "rei_1pct_alloc",
        "http200_p95_s", "http200_p99_s", "http200_p999_s",
        "sched_slo200ms_viol_pct", "sched_slo500ms_viol_pct", "sched_slo1000ms_viol_pct",
        "hot_frac",
    ]
    rows = []
    for keys, g in df.groupby(group_cols, sort=True, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        rec = dict(zip(group_cols, keys))
        rec["n"] = int(len(g))
        for m in metrics:
            vals = g[m].dropna().to_numpy(dtype=float)
            mean, lo, hi = bootstrap_ci(vals)
            rec[f"{m}_mean"] = mean
            rec[f"{m}_sd"] = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
            rec[f"{m}_median"] = float(np.median(vals)) if len(vals) else None
            rec[f"{m}_iqr"] = float(np.quantile(vals, 0.75) - np.quantile(vals, 0.25)) if len(vals) else None
            rec[f"{m}_min"] = float(vals.min()) if len(vals) else None
            rec[f"{m}_max"] = float(vals.max()) if len(vals) else None
            rec[f"{m}_ci_lo"] = lo
            rec[f"{m}_ci_hi"] = hi
        rows.append(rec)
    return pd.DataFrame(rows)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    campaigns = ("revision_campaign", "expansion_v2", "expansion_r2", "expansion_r3", "expansion_r4")
    rows = []
    for camp in campaigns:
        croot = LIVE_BASE / camp
        if not croot.exists():
            continue
        for comp in sorted(croot.rglob("COMPLETE")):
            run_dir = comp.parent
            parts = run_dir.relative_to(croot).parts
            if any(x in p for p in parts for x in ("smoke", "_inconclusive_", "_incomplete_")):
                continue
            rec = process_any_run(run_dir, camp)
            if rec is not None:
                rows.append(rec)

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "r4_all_runs.csv", index=False)
    print(f"Collected {len(df)} ACCEPT runs across {list(df['campaign'].value_counts().to_dict().items())}")

    # 1. Full group summary
    sdf = agg_df(df, ["campaign", "batch", "dataset", "arm", "warmup_s", "duration_s"])
    sdf.to_csv(OUT_DIR / "r4_summary_ci.csv", index=False)

    # 2. 120s Parity Summary (T1): R4 task1_120s_* + Phase A 300s + Phase A first-120s sub-window
    p120 = df[(df["campaign"] == "expansion_r4") & (df["batch"].isin(["task1_120s_w120", "task1_120s_w30"]))]
    agg_df(p120, ["batch", "dataset", "arm", "warmup_s", "duration_s"]).to_csv(OUT_DIR / "r4_120s_parity_summary.csv", index=False)

    pa = df[(df["campaign"] == "revision_campaign") & (df["batch"] == "A_core_qos")].copy()
    if not pa.empty:
        pa_sub = []
        for (ds, arm), g in pa.groupby(["dataset", "arm"]):
            r120, r_lo, r_hi = bootstrap_ci(g["ready_pod_s_first120"].dropna().to_numpy())
            a120, a_lo, a_hi = bootstrap_ci(g["alloc_pod_s_first120"].dropna().to_numpy())
            e120, _, _ = bootstrap_ci(g["err_pct_first120"].dropna().to_numpy())
            pa_sub.append({
                "dataset": ds, "arm": arm, "n": len(g),
                "ready_120_mean": r120, "ready_120_ci_lo": r_lo, "ready_120_ci_hi": r_hi,
                "alloc_120_mean": a120, "alloc_120_ci_lo": a_lo, "alloc_120_ci_hi": a_hi,
                "err_120_mean": e120,
            })
        pd.DataFrame(pa_sub).to_csv(OUT_DIR / "r4_phase_a_first120s.csv", index=False)

    # 3. Reconciled Phase D/F/ExtV2 40-120 RPS sweep (true n=3)
    sweep_mask = df["dataset"].str.startswith(("seasonal_sweep_peak", "burst_sweep_peak"), na=False)
    agg_df(df[sweep_mask], ["dataset", "arm"]).to_csv(OUT_DIR / "r4_sweep_n3_summary.csv", index=False)

    # 4. Reconciled Multi-Pattern 4-vCPU n=5 (NASA, Alibaba, On/off, Growing, Guarded Chaotic, Stepped, Composite 30m)
    mp_mask = (
        ((df["campaign"] == "expansion_r2") & (df["batch"] == "batch2_host_bridge"))
        | ((df["campaign"] == "expansion_v2") & (df["batch"] == "batch5_composite_30m"))
        | ((df["campaign"] == "expansion_r2") & (df["batch"] == "batch4_breakeven") & (df["dataset"] == "composite_30m"))
        | ((df["campaign"] == "expansion_r4") & (df["batch"].isin(["task2_multipattern_n5", "task3_stepped_composite_n5"])))
    )
    agg_df(df[mp_mask], ["dataset", "arm"]).to_csv(OUT_DIR / "r4_multipattern_n5_summary.csv", index=False)

    # 5. Re-audit Table X variable cold-start from raw logs (T4)
    vcs = df[(df["campaign"] == "expansion_r2") & (df["batch"].str.startswith("batch3_var_coldstart"))]
    agg_df(vcs, ["batch", "dataset", "arm"]).to_csv(OUT_DIR / "r4_coldstart_verification.csv", index=False)

    # 6. Held-out sizing validation, I/O-bound microservice, and 3-node multi-node summaries
    ho = df[(df["campaign"] == "expansion_r4") & (df["batch"].str.startswith("task1b_heldout_sizing_validation"))]
    agg_df(ho, ["dataset", "arm", "static_replicas"]).to_csv(OUT_DIR / "r4_heldout_validation_summary.csv", index=False)

    iob = df[(df["campaign"] == "expansion_r4") & (df["batch"] == "task4a_iobound")]
    agg_df(iob, ["dataset", "arm"]).to_csv(OUT_DIR / "r4_iobound_summary.csv", index=False)

    mn = df[(df["campaign"] == "expansion_r4") & (df["batch"] == "task4b_multinode_3node")]
    agg_df(mn, ["dataset", "arm"]).to_csv(OUT_DIR / "r4_multinode_summary.csv", index=False)

    print("R4 analysis tables written to", OUT_DIR.relative_to(ROOT))


if __name__ == "__main__":
    main()
