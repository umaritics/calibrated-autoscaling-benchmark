#!/usr/bin/env python3
"""Post-completion analyzer for the R2 Reviewer-Suggestions Campaign (expansion_r2).
Runs analyze_runs.py on completed R2 cells, computes tail/SLO metrics across all 3 campaigns,
and produces:
  - r2_target_frontier.csv       (Suggestion 6: 50/60/65/70/75/80% seasonal & burst frontier)
  - r2_host_unification.csv      (Suggestion 2: 8-vCPU vs 4-vCPU NASA & Alibaba comparison)
  - r2_host_anova.json           (Suggestion 2: Two-way ANOVA eta^2_host vs eta^2_policy)
  - r2_variable_coldstart_dist.csv & r2_coldstart_realizations.csv (Suggestion 7)
  - r2_breakeven_model.csv & r2_breakeven_summary.json (Suggestion 1)
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
LIVE_BASE = ROOT / "results/live_trace_phase"
R2_BASE = LIVE_BASE / "expansion_r2"
OUT_DIR = R2_BASE / "analysis"
sys.path.insert(0, str(ROOT / "scripts/live"))
from analyze_runs import analyze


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


def cohens_d(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if len(a) < 2 or len(b) < 2:
        return None
    va, vb = a.var(ddof=1), b.var(ddof=1)
    pooled = np.sqrt(((len(a) - 1) * va + (len(b) - 1) * vb) / (len(a) + len(b) - 2))
    return float((a.mean() - b.mean()) / pooled) if pooled > 0 else None


def ensure_r2_analyzed() -> None:
    for comp in sorted(R2_BASE.rglob("COMPLETE")):
        run_dir = comp.parent
        if "smoke" in run_dir.relative_to(R2_BASE).parts:
            continue
        if not (run_dir / "summary.json").exists():
            analyze(run_dir)


def run_tail_slo() -> pd.DataFrame:
    subprocess.run(
        [sys.executable, str(ROOT / "scripts/live/compute_tail_slo_metrics.py")],
        cwd=ROOT,
        check=True,
    )
    return pd.read_csv(OUT_DIR / "tail_slo_all_runs.csv")


def build_target_frontier(df: pd.DataFrame) -> None:
    target_arms = {
        "hpa_target50": 50,
        "hpa_target60": 60,
        "hpa_target65": 65,
        "calibrated_hpa": 70,
        "hpa_target75": 75,
        "hpa_target80": 80,
    }
    sub = df[df["arm"].isin(target_arms) & df["dataset"].isin(["seasonal_qos_300s", "burst_qos_300s"])].copy()
    if sub.empty:
        return
    # Merge hot_fraction from summary.json
    hots = []
    for p in sub["path"]:
        s = json.loads((LIVE_BASE / p / "summary.json").read_text())
        hots.append(s.get("cpu_hot_sample_fraction"))
    sub["hot_frac"] = hots
    sub["target_pct"] = sub["arm"].map(target_arms)

    rows = []
    for (ds, tgt, arm), g in sub.groupby(["dataset", "target_pct", "arm"], sort=True):
        rec = {"dataset": ds, "target_pct": tgt, "arm": arm, "n": int(len(g))}
        for col in ("error_pct", "pod_s", "rei", "hot_frac", "p95_s", "p99_s", "slo200ms_viol_pct", "slo500ms_viol_pct", "slo1000ms_viol_pct"):
            m, lo, hi = bootstrap_ci(g[col].dropna().to_numpy())
            rec[f"{col}_mean"] = m
            rec[f"{col}_ci_lo"] = lo
            rec[f"{col}_ci_hi"] = hi
        rows.append(rec)
    pd.DataFrame(rows).sort_values(["dataset", "target_pct"]).to_csv(OUT_DIR / "r2_target_frontier.csv", index=False)


def build_host_unification(df: pd.DataFrame) -> None:
    # Compare 4-vCPU R2 NASA/Alibaba runs vs 8-vCPU NASA (nasa_three_repeat) & Alibaba (alibaba_first_comparison)
    r2_bridge = df[(df["campaign"] == "expansion_r2") & (df["batch"] == "batch2_host_bridge")].copy()
    if r2_bridge.empty:
        return
    rows = []
    for _, r in r2_bridge.iterrows():
        rows.append({
            "host": "4-vCPU VM",
            "dataset": r["dataset"],
            "arm": r["arm"],
            "repeat": r["repeat"],
            "error_pct": r["error_pct"],
            "pod_s": r["pod_s"],
            "rei": r["rei"],
            "p95_s": r["p95_s"],
            "p99_s": r["p99_s"],
        })

    # Load 8-vCPU NASA (accepted repeats)
    nasa_dir = LIVE_BASE / "nasa_three_repeat/nasa"
    if nasa_dir.exists():
        for sum_f in sorted(nasa_dir.rglob("summary.json")):
            s = json.loads(sum_f.read_text())
            if s.get("decision") == "ACCEPT":
                rows.append({
                    "host": "8-vCPU host",
                    "dataset": "nasa",
                    "arm": s.get("arm"),
                    "repeat": s.get("repeat"),
                    "error_pct": 100.0 * float(s.get("error_rate") or 0.0),
                    "pod_s": s.get("pod_seconds"),
                    "rei": s.get("resource_efficiency_index"),
                    "p95_s": s.get("p95_latency_s"),
                    "p99_s": s.get("p99_latency_s"),
                })

    # Load 8-vCPU Alibaba
    ali_csv = LIVE_BASE / "alibaba_first_comparison/comparison.csv"
    if ali_csv.exists():
        adf = pd.read_csv(ali_csv)
        for _, r in adf.iterrows():
            rows.append({
                "host": "8-vCPU host",
                "dataset": "alibaba",
                "arm": r.get("arm"),
                "repeat": 1,
                "error_pct": float(r.get("error_rate", 0.0)) * 100.0 if float(r.get("error_rate", 0.0)) <= 1.0 else float(r.get("error_rate", 0.0)),
                "pod_s": r.get("pod_seconds"),
                "rei": r.get("resource_efficiency_index"),
                "p95_s": r.get("p95_latency_s"),
                "p99_s": r.get("p99_latency_s"),
            })

    hdf = pd.DataFrame(rows)
    hdf.to_csv(OUT_DIR / "r2_host_unification.csv", index=False)

    # Two-way variance decomposition on NASA (hosts x {strawman_hpa, calibrated_hpa, holtwinters})
    nasa_sub = hdf[(hdf["dataset"] == "nasa") & (hdf["arm"].isin(["strawman_hpa", "calibrated_hpa", "holtwinters"]))].copy()
    anova_out = {}
    if not nasa_sub.empty:
        for metric in ("pod_s", "error_pct", "rei"):
            y = nasa_sub[metric].to_numpy(dtype=float)
            grand = y.mean()
            ss_tot = float(((y - grand) ** 2).sum())
            ss_host = sum(len(g) * (g[metric].mean() - grand) ** 2 for _, g in nasa_sub.groupby("host"))
            ss_arm = sum(len(g) * (g[metric].mean() - grand) ** 2 for _, g in nasa_sub.groupby("arm"))
            anova_out[f"nasa_{metric}"] = {
                "ss_total": ss_tot,
                "eta2_host": float(ss_host / ss_tot) if ss_tot > 0 else 0.0,
                "eta2_policy": float(ss_arm / ss_tot) if ss_tot > 0 else 0.0,
                "d_host_holtwinters": cohens_d(
                    nasa_sub[(nasa_sub["host"] == "4-vCPU VM") & (nasa_sub["arm"] == "holtwinters")][metric],
                    nasa_sub[(nasa_sub["host"] == "8-vCPU host") & (nasa_sub["arm"] == "holtwinters")][metric],
                ),
            }
    (OUT_DIR / "r2_host_anova.json").write_text(json.dumps(anova_out, indent=2))


def build_variable_coldstart(df: pd.DataFrame) -> None:
    sub = df[(df["campaign"] == "expansion_r2") & (df["batch"] == "batch3_var_coldstart")].copy()
    if sub.empty:
        return
    # Extract cold-start realizations from pod_startup_logs.txt
    real_rows = []
    delay_re = re.compile(r"COLD_START_DELAY_S=([0-9.]+)\s+DIST=(\S+)\s+POD=(\S+)")
    for _, r in sub.iterrows():
        log_f = LIVE_BASE / r["path"] / "pod_startup_logs.txt"
        if log_f.exists():
            for m in delay_re.finditer(log_f.read_text(errors="ignore")):
                real_rows.append({
                    "path": r["path"],
                    "arm": r["arm"],
                    "repeat": r["repeat"],
                    "delay_s": float(m.group(1)),
                    "dist": m.group(2),
                    "pod": m.group(3),
                })
    if real_rows:
        pd.DataFrame(real_rows).to_csv(OUT_DIR / "r2_coldstart_realizations.csv", index=False)

    # Determine distribution label from metadata.json manifest
    dists = []
    for p in sub["path"]:
        meta = json.loads((LIVE_BASE / p / "metadata.json").read_text())
        man = str(meta.get("manifest", ""))
        dists.append("lognormal" if "lognormal" in man else "uniform_5_25")
    sub["dist"] = dists

    rows = []
    for (dist, arm), g in sub.groupby(["dist", "arm"], sort=True):
        rec = {"dist": dist, "arm": arm, "n": int(len(g))}
        for col in ("error_pct", "pod_s", "rei", "p95_s", "p99_s", "slo200ms_viol_pct", "slo500ms_viol_pct", "slo1000ms_viol_pct"):
            arr = g[col].dropna().to_numpy()
            m, lo, hi = bootstrap_ci(arr)
            rec[f"{col}_mean"] = m
            rec[f"{col}_sd"] = float(arr.std(ddof=1)) if len(arr) > 1 else 0.0
            rec[f"{col}_median"] = float(np.median(arr)) if len(arr) else None
            rec[f"{col}_iqr"] = float(np.quantile(arr, 0.75) - np.quantile(arr, 0.25)) if len(arr) else None
            rec[f"{col}_min"] = float(arr.min()) if len(arr) else None
            rec[f"{col}_max"] = float(arr.max()) if len(arr) else None
            rec[f"{col}_ci_lo"] = lo
            rec[f"{col}_ci_hi"] = hi
        rows.append(rec)
    pd.DataFrame(rows).to_csv(OUT_DIR / "r2_variable_coldstart_dist.csv", index=False)


def build_breakeven_model(df: pd.DataFrame) -> None:
    sub = df[df["dataset"].isin(["composite_30m", "burst_freq_1x_600s", "burst_freq_2x_600s", "burst_freq_3x_600s"])].copy()
    if sub.empty:
        return
    rows = []
    for (ds, arm), g in sub.groupby(["dataset", "arm"], sort=True):
        rec = {"dataset": ds, "arm": arm, "n": int(len(g))}
        for col in ("error_pct", "pod_s", "rei", "p95_s", "p99_s", "slo500ms_viol_pct"):
            m, lo, hi = bootstrap_ci(g[col].dropna().to_numpy())
            rec[f"{col}_mean"] = m
            rec[f"{col}_ci_lo"] = lo
            rec[f"{col}_ci_hi"] = hi
        rows.append(rec)
    bdf = pd.DataFrame(rows)
    bdf.to_csv(OUT_DIR / "r2_breakeven_model.csv", index=False)

    # Analytical break-even summary:
    # Valley waste rate per quiet second: (R_min - R_valley) pods/s.
    # For R_min=5 and 10 RPS valley (R_valley ~ 1 pod), waste = 4 pod-s/s.
    # Compared to calibrated_hpa (R_min=1) which drops ~N_drop(d) requests per burst,
    # cost-per-prevented-drop = (4 * (T_inter - T_burst)) / N_drop(d).
    summary = {
        "datasets_observed": sorted(sub["dataset"].unique().tolist()),
        "empirical_summary": rows,
        "analytical_note": "Break-even burst inter-arrival time T* equates floor valley-waste cost against reactive HPA burst SLO-penalty tolerance.",
    }
    (OUT_DIR / "r2_breakeven_summary.json").write_text(json.dumps(summary, indent=2))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ensure_r2_analyzed()
    df = run_tail_slo()
    build_target_frontier(df)
    build_host_unification(df)
    build_variable_coldstart(df)
    build_breakeven_model(df)
    print(f"R2 analysis complete in {OUT_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
