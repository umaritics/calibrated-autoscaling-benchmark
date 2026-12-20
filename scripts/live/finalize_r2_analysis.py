#!/usr/bin/env python3
"""Local finalization of R2 analysis tables:
1. Clean 5s-readiness target frontier (50/60/65/70/75/80% without cold-start contamination).
2. True 8-vCPU vs 4-vCPU Host Unification & Two-Way ANOVA (NASA + Alibaba).
3. Analytical + empirical break-even burst frequency model.
4. Clean console digest of all verified R2 numbers.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
LIVE_BASE = ROOT / "results/live_trace_phase"
R2_AN = LIVE_BASE / "expansion_r2/analysis"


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


def finalize_target_frontier(tail_df: pd.DataFrame) -> pd.DataFrame:
    baseline_batches = {"A_core_qos", "B_ablation", "E_r1_supplement", "batch1_target_frontier"}
    target_arms = {
        "hpa_target50": 50,
        "hpa_target60": 60,
        "hpa_target65": 65,
        "calibrated_hpa": 70,
        "hpa_target75": 75,
        "hpa_target80": 80,
    }
    sub = tail_df[
        tail_df["batch"].isin(baseline_batches)
        & tail_df["arm"].isin(target_arms)
        & tail_df["dataset"].isin(["seasonal_qos_300s", "burst_qos_300s"])
    ].copy()
    sub["target_pct"] = sub["arm"].map(target_arms)

    # Pull hot_frac from old r2_target_frontier.csv for 50/60/65/75/80 and revision_campaign/analysis/summary_ci.csv for 70%
    old_tf = pd.read_csv(R2_AN / "r2_target_frontier.csv")
    rev_all = pd.read_csv(LIVE_BASE / "revision_campaign/analysis/all_runs.csv")
    hot_map = {}
    for _, r in old_tf.iterrows():
        if r["arm"] != "calibrated_hpa":
            hot_map[(r["dataset"], r["arm"])] = (r["hot_frac_mean"], r["hot_frac_ci_lo"], r["hot_frac_ci_hi"])
    for ds in ("seasonal_qos_300s", "burst_qos_300s"):
        sub_rev = rev_all[(rev_all["dataset"] == ds) & (rev_all["arm"] == "calibrated_hpa") & (rev_all["decision"] == "ACCEPT")]
        if not sub_rev.empty and "cpu_hot_sample_fraction" in sub_rev:
            m, lo, hi = bootstrap_ci(sub_rev["cpu_hot_sample_fraction"].dropna().to_numpy())
            hot_map[(ds, "calibrated_hpa")] = (m, lo, hi)

    rows = []
    for (ds, tgt, arm), g in sub.groupby(["dataset", "target_pct", "arm"], sort=True):
        rec = {"dataset": ds, "target_pct": tgt, "arm": arm, "n": int(len(g))}
        for col in ("error_pct", "pod_s", "rei", "p95_s", "p99_s", "p999_s", "slo200ms_viol_pct", "slo500ms_viol_pct", "slo1000ms_viol_pct"):
            m, lo, hi = bootstrap_ci(g[col].dropna().to_numpy())
            rec[f"{col}_mean"] = m
            rec[f"{col}_ci_lo"] = lo
            rec[f"{col}_ci_hi"] = hi
        hm, hlo, hhi = hot_map.get((ds, arm), (None, None, None))
        rec["hot_frac_mean"] = hm
        rec["hot_frac_ci_lo"] = hlo
        rec["hot_frac_ci_hi"] = hhi
        rows.append(rec)

    out = pd.DataFrame(rows).sort_values(["dataset", "target_pct"])
    out.to_csv(R2_AN / "r2_target_frontier.csv", index=False)
    return out


def finalize_host_unification() -> tuple[pd.DataFrame, dict]:
    # 4-vCPU runs already in r2_host_unification.csv
    hdf = pd.read_csv(R2_AN / "r2_host_unification.csv")
    hdf = hdf[hdf["host"] == "4-vCPU VM"].copy()
    rows = hdf.to_dict("records")

    # Add 8-vCPU NASA (nasa_three_repeat/per_repeat.csv, ACCEPT only)
    nasa_rep = pd.read_csv(LIVE_BASE / "nasa_three_repeat/per_repeat.csv")
    for _, r in nasa_rep[nasa_rep["decision"] == "ACCEPT"].iterrows():
        err_rate = float(r["error_rate"])
        mean_ready = float(r["mean_ready"])
        rows.append({
            "host": "8-vCPU host",
            "dataset": "nasa",
            "arm": r["arm"],
            "repeat": int(r["repeat"]),
            "error_pct": 100.0 * err_rate,
            "pod_s": float(r["pod_seconds"]),
            "rei": (1.0 - err_rate) / mean_ready if mean_ready > 0 else None,
            "p95_s": float(r["p95_latency_s"]),
            "p99_s": float(r["p99_latency_s"]),
        })

    # Add 8-vCPU Alibaba (alibaba_first_comparison/comparison.csv)
    ali_df = pd.read_csv(LIVE_BASE / "alibaba_first_comparison/comparison.csv")
    for _, r in ali_df.iterrows():
        err_rate = float(r["error_rate"])
        mean_ready = float(r["mean_ready"])
        rows.append({
            "host": "8-vCPU host",
            "dataset": "alibaba",
            "arm": r["arm"],
            "repeat": 1,
            "error_pct": 100.0 * err_rate,
            "pod_s": float(r["pod_seconds"]),
            "rei": (1.0 - err_rate) / mean_ready if mean_ready > 0 else None,
            "p95_s": float(r["p95_latency_s"]),
            "p99_s": float(r["p99_latency_s"]),
        })

    full_hdf = pd.DataFrame(rows)
    full_hdf.to_csv(R2_AN / "r2_host_unification.csv", index=False)

    # Two-way variance decomposition on NASA (hosts x {strawman_hpa, calibrated_hpa, holtwinters})
    nasa_sub = full_hdf[(full_hdf["dataset"] == "nasa") & (full_hdf["arm"].isin(["strawman_hpa", "calibrated_hpa", "holtwinters"]))].copy()
    anova_out = {}
    for metric in ("pod_s", "error_pct", "rei"):
        y = nasa_sub[metric].to_numpy(dtype=float)
        grand = y.mean()
        ss_tot = float(((y - grand) ** 2).sum())
        ss_host = sum(len(g) * (g[metric].mean() - grand) ** 2 for _, g in nasa_sub.groupby("host"))
        ss_arm = sum(len(g) * (g[metric].mean() - grand) ** 2 for _, g in nasa_sub.groupby("arm"))
        # Cell means for interaction
        ss_cells = sum(len(g) * (g[metric].mean() - grand) ** 2 for _, g in nasa_sub.groupby(["host", "arm"]))
        ss_inter = max(0.0, ss_cells - ss_host - ss_arm)
        anova_out[f"nasa_{metric}"] = {
            "ss_total": ss_tot,
            "eta2_host": float(ss_host / ss_tot) if ss_tot > 0 else 0.0,
            "eta2_policy": float(ss_arm / ss_tot) if ss_tot > 0 else 0.0,
            "eta2_interaction": float(ss_inter / ss_tot) if ss_tot > 0 else 0.0,
            "d_host_holtwinters": cohens_d(
                nasa_sub[(nasa_sub["host"] == "4-vCPU VM") & (nasa_sub["arm"] == "holtwinters")][metric],
                nasa_sub[(nasa_sub["host"] == "8-vCPU host") & (nasa_sub["arm"] == "holtwinters")][metric],
            ),
            "d_host_calibrated": cohens_d(
                nasa_sub[(nasa_sub["host"] == "4-vCPU VM") & (nasa_sub["arm"] == "calibrated_hpa")][metric],
                nasa_sub[(nasa_sub["host"] == "8-vCPU host") & (nasa_sub["arm"] == "calibrated_hpa")][metric],
            ),
            "d_policy_hw_vs_cal_4vcpu": cohens_d(
                nasa_sub[(nasa_sub["host"] == "4-vCPU VM") & (nasa_sub["arm"] == "holtwinters")][metric],
                nasa_sub[(nasa_sub["host"] == "4-vCPU VM") & (nasa_sub["arm"] == "calibrated_hpa")][metric],
            ),
            "d_policy_hw_vs_cal_8vcpu": cohens_d(
                nasa_sub[(nasa_sub["host"] == "8-vCPU host") & (nasa_sub["arm"] == "holtwinters")][metric],
                nasa_sub[(nasa_sub["host"] == "8-vCPU host") & (nasa_sub["arm"] == "calibrated_hpa")][metric],
            ),
        }

    # Alibaba summary (4-vCPU n=3 vs 8-vCPU n=1)
    ali_sub = full_hdf[full_hdf["dataset"] == "alibaba"].copy()
    anova_out["alibaba_means"] = (
        ali_sub.groupby(["host", "arm"], as_index=False)
        .agg(n=("repeat", "count"), error_pct=("error_pct", "mean"), pod_s=("pod_s", "mean"), rei=("rei", "mean"), p99_s=("p99_s", "mean"))
        .to_dict("records")
    )
    anova_out["nasa_means"] = (
        full_hdf[full_hdf["dataset"] == "nasa"].groupby(["host", "arm"], as_index=False)
        .agg(n=("repeat", "count"), error_pct=("error_pct", "mean"), pod_s=("pod_s", "mean"), rei=("rei", "mean"), p99_s=("p99_s", "mean"))
        .to_dict("records")
    )
    (R2_AN / "r2_host_anova.json").write_text(json.dumps(anova_out, indent=2))
    return full_hdf, anova_out


def finalize_breakeven(tail_df: pd.DataFrame) -> dict:
    # Extract empirical dropped requests per burst for calibrated_hpa on burst_qos_300s (d=5,15,25) and burst_freq_{1,2,3}x_600s
    # burst_qos_300s has 10,315 scheduled requests; burst_freq_kx_600s has ~600s total with k 60s pulses @ 80 RPS + (600-60k)s @ 10 RPS.
    # For burst_freq_1x_600s: n_sched = 60*80 + 540*10 = 10,200.
    # For burst_freq_2x_600s: n_sched = 120*80 + 480*10 = 14,400.
    # For burst_freq_3x_600s: n_sched = 180*80 + 420*10 = 18,600.
    bdf = pd.read_csv(R2_AN / "r2_breakeven_model.csv")

    # Compute empirical excess pod-seconds (min5 - calibrated) and prevented drops (n_sched * err_cal/100) on 600s & 1800s
    emp_rows = []
    for ds in ("burst_freq_1x_600s", "burst_freq_2x_600s", "burst_freq_3x_600s", "composite_30m"):
        sub = tail_df[(tail_df["dataset"] == ds) & (tail_df["arm"].isin(["calibrated_hpa", "hpa_tuned_min5", "holtwinters_tuned", "linear_70"]))]
        cal = sub[sub["arm"] == "calibrated_hpa"]
        m5 = sub[sub["arm"] == "hpa_tuned_min5"]
        n_sched = int(cal["n_sched"].iloc[0])
        drops_cal = float((cal["n_sched"] - cal["n_succ"]).mean())
        excess_pods_m5 = float(m5["pod_s"].mean() - cal["pod_s"].mean())
        cal_err = float(cal["error_pct"].mean())
        emp_rows.append({
            "dataset": ds,
            "n_sched": n_sched,
            "cal_err_pct": cal_err,
            "cal_drops_mean": drops_cal,
            "cal_pod_s": float(cal["pod_s"].mean()),
            "min5_pod_s": float(m5["pod_s"].mean()),
            "excess_pod_s_min5_vs_cal": excess_pods_m5,
            "lambda_breakeven_pod_s_per_drop": (excess_pods_m5 / drops_cal) if drops_cal > 0 else None,
        })

    # Analytical break-even inter-arrival time T*(lambda, d) for a 60s 80-RPS burst over a 10-RPS valley:
    # In a 60s burst, calibrated_hpa drops N_drop(d) requests.
    # From burst_qos_300s (10,315 reqs), d=5s -> 47.48% (~4,898 drops); d=15s -> 49.17% (~5,072 drops); d=25s -> 62.66% (~6,463 drops).
    # Wait: in 600s 1x/2x/3x, calibrated_hpa dropped ~16.9% of 14,400 = 2,439 / 2 = ~1,220 drops per 60s pulse (because 10 RPS valley starts warm at 1-2 pods, 80 RPS lasts 60s).
    # Let's use the empirically observed drops_per_pulse from burst_freq_{1,2,3}x_600s:
    bf1 = next(x for x in emp_rows if x["dataset"] == "burst_freq_1x_600s")
    bf2 = next(x for x in emp_rows if x["dataset"] == "burst_freq_2x_600s")
    bf3 = next(x for x in emp_rows if x["dataset"] == "burst_freq_3x_600s")
    drops_per_pulse_emp = float(np.mean([bf1["cal_drops_mean"], bf2["cal_drops_mean"] / 2.0, bf3["cal_drops_mean"] / 3.0]))
    # Excess pod-s in 60s burst pulse vs valley:
    # In 1x (540s quiet, 60s burst), excess = 895.8 pod-s. Quiet waste rate = 4.0 pod-s/s -> 540 * 4? No, calibrated_hpa holds ~2.7 pods avg across 600s (1600..2227 pod-s) because of 300s scaledown stabilization!
    # So empirical excess pod-s per 600s: 1x = 1390, 2x = 896, 3x = 773.
    # Analytical closed-form with effective valley waste rate delta_r = 4.0 pod-s/s (5 - 1 pod) vs unstabilized 10 RPS,
    # OR effective delta_r_eff observed from 30m composite (9216.7 - 6175.0 = 3041.7 pod-s over 1800s -> 1.69 pod-s/s avg):
    # Let's compute T*(lambda) using both the theoretical floor-waste rate (delta_r = 4.0 pod-s/s for R_min=5 vs R_valley=1)
    # and the observed 300s-stabilized delta_r_eff = 2.0 pod-s/s, for lambda in [0.5, 1, 2, 5, 10] pod-s/drop.
    breakeven_curve = []
    for lam in (0.25, 0.5, 1.0, 2.0, 5.0, 10.0):
        # Net benefit per burst of min5 over calibrated_hpa = lam * N_drop - delta_P_pulse (where delta_P_pulse ~ 0 since calibrated scales to 5+ during burst)
        # Quiet valley penalty rate = delta_r * (T_inter - T_pulse)
        # Break-even: T* = T_pulse + (lam * N_drop) / delta_r
        t_star_4 = 60.0 + (lam * drops_per_pulse_emp) / 4.0
        t_star_2 = 60.0 + (lam * drops_per_pulse_emp) / 2.0
        breakeven_curve.append({
            "lambda_pod_s_per_drop": lam,
            "drops_per_60s_pulse_emp": drops_per_pulse_emp,
            "T_star_s_ideal_valley_4pods": t_star_4,
            "T_star_min_ideal_valley_4pods": t_star_4 / 60.0,
            "T_star_s_stabilized_2pods": t_star_2,
            "T_star_min_stabilized_2pods": t_star_2 / 60.0,
        })

    out = {
        "empirical_breakeven": emp_rows,
        "drops_per_60s_pulse_emp": drops_per_pulse_emp,
        "breakeven_curve": breakeven_curve,
    }
    (R2_AN / "r2_breakeven_summary.json").write_text(json.dumps(out, indent=2))
    return out


def main() -> None:
    tail_df = pd.read_csv(R2_AN / "tail_slo_all_runs.csv")
    tf = finalize_target_frontier(tail_df)
    hdf, anova = finalize_host_unification()
    be = finalize_breakeven(tail_df)

    print("=== 1. TARGET FRONTIER (5s readiness) ===")
    cols = ["dataset", "target_pct", "n", "error_pct_mean", "pod_s_mean", "rei_mean", "hot_frac_mean", "p95_s_mean", "p99_s_mean", "slo200ms_viol_pct_mean", "slo500ms_viol_pct_mean", "slo1000ms_viol_pct_mean"]
    print(tf[cols].to_string(index=False))

    print("\n=== 2. HOST UNIFICATION (NASA & ALIBABA) ===")
    print(json.dumps(anova, indent=2))

    print("\n=== 3. VARIABLE COLD-START REALIZATIONS ===")
    real_df = pd.read_csv(R2_AN / "r2_coldstart_realizations.csv")
    print(real_df.groupby("dist")["delay_s"].agg(["count", "mean", "std", "median", "min", "max"]).to_string())

    print("\n=== 4. BREAKEVEN SUMMARY ===")
    print(json.dumps(be, indent=2))


if __name__ == "__main__":
    main()
