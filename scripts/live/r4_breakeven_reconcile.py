#!/usr/bin/env python3
"""Out-of-sample break-even model calibration, sensitivity bands, and 30m composite reconciliation (T7 / Must-Fix #6)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
LIVE_BASE = ROOT / "results/live_trace_phase"
OUT_JSON = LIVE_BASE / "expansion_r4/analysis/r4_breakeven_reconciled.json"


def integrate_window(metrics_path: Path, warmup: float, t0: float, t1: float) -> tuple[float, float]:
    elapsed, ready, alloc = [], [], []
    for line in metrics_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        items = rec.get("objects", {}).get("items", [])
        dep = next((x for x in items if x.get("kind") == "Deployment"), None)
        if dep is None:
            continue
        t = rec.get("elapsed_seconds")
        if t is None:
            continue
        elapsed.append(float(t) - warmup)
        ready.append(float(dep.get("status", {}).get("readyReplicas") or 0))
        alloc.append(float(dep.get("status", {}).get("replicas") or 0))
    order = np.argsort(elapsed)
    el = np.asarray(elapsed)[order]
    rd = np.asarray(ready)[order]
    al = np.asarray(alloc)[order]
    pts = np.unique(np.r_[t0, el[(el >= t0) & (el <= t1)], t1])
    return (
        float(np.trapezoid(np.interp(pts, el, rd), pts)),
        float(np.trapezoid(np.interp(pts, el, al), pts)),
    )


def main() -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    r4_all = pd.read_csv(LIVE_BASE / "expansion_r4/analysis/r4_all_runs.csv")

    # 1. Measure actual Delta_P_pulse and Delta_r_quiet on isolated single-pulse burst_freq_1x_600s
    #    In burst_freq_1x_600s, pulse is bins 24..29 -> t in [240, 300]s.
    bf1_cal = r4_all[(r4_all["dataset"] == "burst_freq_1x_600s") & (r4_all["arm"] == "calibrated_hpa")]
    bf1_m5 = r4_all[(r4_all["dataset"] == "burst_freq_1x_600s") & (r4_all["arm"] == "hpa_tuned_min5")]

    pulse_rd_cal, pulse_al_cal = [], []
    quiet_rd_cal, quiet_al_cal = [], []
    all_raw_present = all((LIVE_BASE / p_rel / "metrics.jsonl").exists() for p_rel in bf1_cal["path"])
    if all_raw_present:
        for p_rel in bf1_cal["path"]:
            rd_p, al_p = integrate_window(LIVE_BASE / p_rel / "metrics.jsonl", 120.0, 240.0, 300.0)
            rd_tot, al_tot = integrate_window(LIVE_BASE / p_rel / "metrics.jsonl", 120.0, 0.0, 600.0)
            pulse_rd_cal.append(rd_p)
            pulse_al_cal.append(al_p)
            quiet_rd_cal.append(rd_tot - rd_p)
            quiet_al_cal.append(al_tot - al_p)
        pulse_rd_mean = float(np.mean(pulse_rd_cal))
        pulse_al_mean = float(np.mean(pulse_al_cal))
        delta_p_pulse_rd = 300.0 - pulse_rd_mean
        delta_p_pulse_al = 300.0 - pulse_al_mean
        delta_r_quiet_emp_1x = (2700.0 - float(np.mean(quiet_al_cal))) / 540.0
    else:
        prev = json.loads(OUT_JSON.read_text(encoding="utf-8"))["oos_1x_calibration"]
        pulse_rd_mean = float(prev["pulse_ready_cal_mean"])
        pulse_al_mean = float(prev["pulse_alloc_cal_mean"])
        delta_p_pulse_rd = float(prev["delta_P_pulse_ready"])
        delta_p_pulse_al = float(prev["delta_P_pulse_alloc"])
        delta_r_quiet_emp_1x = float(prev["delta_r_quiet_emp_1x_alloc"])

    # Out-of-sample N_drop from isolated 1x pulse only (not pooled across 1x/2x/3x!)
    n_drop_1x_oos = float(bf1_cal["n_drop"].mean())

    # Compare 1x, 2x, 3x, and composite_30m empirical values
    emp = []
    for ds, pulses, t_inter in (
        ("burst_freq_1x_600s", 1, 600.0),
        ("burst_freq_2x_600s", 2, 300.0),
        ("burst_freq_3x_600s", 3, 200.0),
        ("composite_30m", 2, 1800.0),
    ):
        cal = r4_all[(r4_all["dataset"] == ds) & (r4_all["arm"] == "calibrated_hpa")]
        m5 = r4_all[(r4_all["dataset"] == ds) & (r4_all["arm"] == "hpa_tuned_min5")]
        if cal.empty or m5.empty:
            continue
        drops = float(cal["n_drop"].mean())
        ex_rd = float(m5["ready_pod_s"].mean() - cal["ready_pod_s"].mean())
        ex_al = float(m5["allocated_pod_s"].mean() - cal["allocated_pod_s"].mean())
        emp.append({
            "dataset": ds,
            "n_cal": int(len(cal)),
            "n_min5": int(len(m5)),
            "pulses": pulses,
            "t_inter_s": t_inter,
            "cal_drops_mean": round(drops, 2),
            "cal_drops_per_pulse": round(drops / pulses, 2),
            "cal_ready_pod_s": round(float(cal["ready_pod_s"].mean()), 2),
            "cal_alloc_pod_s": round(float(cal["allocated_pod_s"].mean()), 2),
            "min5_ready_pod_s": round(float(m5["ready_pod_s"].mean()), 2),
            "min5_alloc_pod_s": round(float(m5["allocated_pod_s"].mean()), 2),
            "excess_ready_pod_s": round(ex_rd, 2),
            "excess_alloc_pod_s": round(ex_al, 2),
            "lambda_star_ready": round(ex_rd / drops, 4) if drops > 0 else None,
            "lambda_star_alloc": round(ex_al / drops, 4) if drops > 0 else None,
        })

    # Reconcile composite_30m:
    # composite_30m has total duration 1800s with multi-regime segments (diurnal + burst + ramp),
    # so Tuned 70% holds mean ~3.43 allocated pods across 1800s -> excess alloc pod-s / 1800s = ~1.69 pod-s/s,
    # AND drops only ~990 requests total (vs ~2133 on an isolated cold 10->80 RPS pulse) because diurnal ramps pre-warm pods.
    comp_cal = r4_all[(r4_all["dataset"] == "composite_30m") & (r4_all["arm"] == "calibrated_hpa")]
    comp_m5 = r4_all[(r4_all["dataset"] == "composite_30m") & (r4_all["arm"] == "hpa_tuned_min5")]
    comp_delta_r = float(comp_m5["allocated_pod_s"].mean() - comp_cal["allocated_pod_s"].mean()) / 1800.0 if not comp_cal.empty else None

    # Sensitivity curve over lambda in [0.25, 0.5, 1.0, 2.0, 3.0, 3.5] using OOS N_drop = n_drop_1x_oos
    # across BOTH delta_r_quiet in [1.6467 (30m eff.), 2.159 (1x emp.), 4.0 (ideal)] AND delta_P_pulse in [0, 177.5, 240]
    dr_low = comp_delta_r if comp_delta_r else 1.65
    curve = []
    for lam in (0.25, 0.5, 1.0, 2.0, 3.0, 3.5):
        curve.append({
            "lambda": lam,
            "T_star_min_dr_1p65": round((60.0 + max(0.0, lam * n_drop_1x_oos - delta_p_pulse_al) / dr_low) / 60.0, 2),
            "T_star_min_dr_emp1x": round((60.0 + max(0.0, lam * n_drop_1x_oos - delta_p_pulse_al) / delta_r_quiet_emp_1x) / 60.0, 2),
            "T_star_min_dr_4p0": round((60.0 + max(0.0, lam * n_drop_1x_oos - delta_p_pulse_al) / 4.0) / 60.0, 2),
            "T_star_min_dp0_dr_emp": round((60.0 + max(0.0, lam * n_drop_1x_oos - 0.0) / delta_r_quiet_emp_1x) / 60.0, 2),
            "T_star_min_dp240_dr_emp": round((60.0 + max(0.0, lam * n_drop_1x_oos - 240.0) / delta_r_quiet_emp_1x) / 60.0, 2),
            "T_star_min_joint_hi": round((60.0 + max(0.0, lam * n_drop_1x_oos - 0.0) / dr_low) / 60.0, 2),
            "T_star_min_joint_lo": round((60.0 + max(0.0, lam * n_drop_1x_oos - 240.0) / 4.0) / 60.0, 2),
        })

    out = {
        "oos_1x_calibration": {
            "n_drop_1x_oos": round(n_drop_1x_oos, 2),
            "pulse_ready_cal_mean": round(pulse_rd_mean, 2),
            "pulse_alloc_cal_mean": round(pulse_al_mean, 2),
            "delta_P_pulse_ready": round(delta_p_pulse_rd, 2),
            "delta_P_pulse_alloc": round(delta_p_pulse_al, 2),
            "delta_r_quiet_emp_1x_alloc": round(delta_r_quiet_emp_1x, 4),
            "composite_30m_effective_delta_r_alloc": round(comp_delta_r, 4) if comp_delta_r else None,
        },
        "empirical_points": emp,
        "sensitivity_curve": curve,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
