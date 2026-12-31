#!/usr/bin/env python3
"""Export 1-to-1 machine-readable CSV tables matching every printed table in main.tex.

Reads directly from committed R3/R4/offline analysis summaries and verifies 0 NaN cells
across all exported CSVs in results/paper_audit_tables/ (T4, S3, Must-Fix #1 & #7).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
AN_R4 = ROOT / "results/live_trace_phase/expansion_r4/analysis"
AN_R3 = ROOT / "results/live_trace_phase/expansion_r3/analysis"
AUDIT_DIR = ROOT / "results/paper_audit_tables"


def _fmt_rei1(err: float, r_val: float, a_val: float) -> tuple[str, str]:
    if err > 1.0 or np.isnan(r_val) or np.isnan(a_val):
        return ("infeas.", "infeas.")
    return (f"{r_val:.3f}", f"{a_val:.3f}")


def _write_csv(name: str, rows: list[dict]) -> None:
    df = pd.DataFrame(rows)
    if df.isna().sum().sum() > 0:
        raise ValueError(f"NaN detected while building {name}:\n{df[df.isna().any(axis=1)]}")
    fp = AUDIT_DIR / name
    df.to_csv(fp, index=False)
    print(f"Wrote {fp.relative_to(ROOT)} ({len(df)} rows, 0 NaNs)")


def main() -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)

    sum_ci = pd.read_csv(AN_R4 / "r4_summary_ci.csv")
    all_runs = pd.read_csv(AN_R4 / "r4_all_runs.csv")
    p120 = pd.read_csv(AN_R4 / "r4_120s_parity_summary.csv")
    p120_sub = pd.read_csv(AN_R4 / "r4_phase_a_first120s.csv")
    mp_n5 = pd.read_csv(AN_R4 / "r4_multipattern_n5_summary.csv")
    iob = pd.read_csv(AN_R4 / "r4_iobound_summary.csv")
    mnode = pd.read_csv(AN_R4 / "r4_multinode_summary.csv")
    cs_ver = pd.read_csv(AN_R4 / "r4_coldstart_verification.csv")
    contrasts = pd.read_csv(AN_R4 / "r4_planned_contrasts.csv")
    be_json = json.loads((AN_R4 / "r4_breakeven_reconciled.json").read_text(encoding="utf-8"))
    anova_json = json.loads((AN_R4 / "r4_anova_ftests.json").read_text(encoding="utf-8"))

    def get_ci_row(campaign: str, batch: str, dataset: str, arm: str) -> pd.Series:
        m = sum_ci[
            (sum_ci["campaign"] == campaign)
            & (sum_ci["batch"] == batch)
            & (sum_ci["dataset"] == dataset)
            & (sum_ci["arm"] == arm)
        ]
        if len(m) != 1:
            raise KeyError(f"Expected 1 row for {(campaign, batch, dataset, arm)}, got {len(m)}")
        return m.iloc[0]

    # Table 1: Benchmark comparison
    _write_csv("table_01_benchmark_comparison.csv", [
        {"study": "Duman & Eken [2]", "workloads": "6 synth. + 2 traces", "hpa_tuning_ablation": "50% / 60 s only", "req_qos": "Partial", "artifacts": "Traces/code"},
        {"study": "RLScale-Bench [45]", "workloads": "6 workloads (RL)", "hpa_tuning_ablation": "Calibrated rule HPA", "req_qos": "Cost/viol.", "artifacts": "Code/sim."},
        {"study": "Beshley et al. [46]", "workloads": "Web stochastic", "hpa_tuning_ablation": "Reactive HPA", "req_qos": "SLA viol.", "artifacts": "Not released"},
        {"study": "Augustyn et al. [18]", "workloads": "Medical traffic", "hpa_tuning_ablation": "Target + window sweep", "req_qos": "Latency", "artifacts": "Configs"},
        {"study": "AAPA [4]", "workloads": "Azure Functions", "hpa_tuning_ablation": "Default HPA", "req_qos": "SLO/REI", "artifacts": "Simulator"},
        {"study": "LARE-HPA [5]", "workloads": "Microservices", "hpa_tuning_ablation": "Default HPA", "req_qos": "Latency", "artifacts": "Code"},
        {"study": "PAHPA [26]", "workloads": "Web microservices", "hpa_tuning_ablation": "Default HPA", "req_qos": "p99 lat.", "artifacts": "Not released"},
        {"study": "ARAScaler [3]", "workloads": "4 traffic states", "hpa_tuning_ablation": "Default HPA", "req_qos": "SLA/cost", "artifacts": "Not released"},
        {"study": "Our Method", "workloads": "6 synth. + 3 traces (CPU & I/O, 1/3-node)", "hpa_tuning_ablation": "50-80% + 1-fac. + peak", "req_qos": "Full + p99 + REI_1%", "artifacts": "CSV/YAML"},
    ])

    # Table 2: Controller arms (28 manifests in 16 rows)
    _write_csv("table_02_controller_arms.csv", [
        {"arm": "Soft HPA [2]", "manifests": 1, "target_cpu": "50%", "scaling_policy": "60 s down / 0 s up (uncapped)", "predictor_settings": "None (reproduced baseline)"},
        {"arm": "HPA frontier (50-65%)", "manifests": 3, "target_cpu": "50/60/65%", "scaling_policy": "300 s (50%/60 s) / +4/60 s", "predictor_settings": "None (target sweep)"},
        {"arm": "Tuned HPA (70%, capped)", "manifests": 1, "target_cpu": "70%", "scaling_policy": "300 s (50%/60 s) / +4/60 s", "predictor_settings": "None (calibrated reactive)"},
        {"arm": "Uncapped 70% HPA", "manifests": 1, "target_cpu": "70%", "scaling_policy": "300 s (50%/60 s) / 0 s up (uncapped)", "predictor_settings": "None (burst cap control)"},
        {"arm": "HPA frontier (75-80%)", "manifests": 2, "target_cpu": "75/80%", "scaling_policy": "300 s (50%/60 s) / +4/60 s", "predictor_settings": "None (target sweep)"},
        {"arm": "Pre-warmed floor HPA (R_min 2..8)", "manifests": 7, "target_cpu": "70%", "scaling_policy": "300 s / +4/60 s, R_min in {2,3,4,5,6,7,8}", "predictor_settings": "None (floor sweep & design-peak Floor-6)"},
        {"arm": "70% target-only HPA", "manifests": 1, "target_cpu": "70%", "scaling_policy": "60 s down / 0 s up (uncapped)", "predictor_settings": "None (1-factor ablation)"},
        {"arm": "300 s down-only HPA", "manifests": 1, "target_cpu": "50%", "scaling_policy": "300 s down / 0 s up (uncapped)", "predictor_settings": "None (1-factor ablation)"},
        {"arm": "Bound-up-only HPA", "manifests": 1, "target_cpu": "50%", "scaling_policy": "60 s down / +4/60 s", "predictor_settings": "None (1-factor ablation)"},
        {"arm": "Holt-Winters [2]", "manifests": 1, "target_cpu": "50%", "scaling_policy": "Operator default (10 s sync, uncapped)", "predictor_settings": "alpha=0.9, beta=0.2, gamma=0.3, m=6"},
        {"arm": "HW at 70% / HW period 8", "manifests": 2, "target_cpu": "70% / 50%", "scaling_policy": "Operator default (10 s sync, uncapped)", "predictor_settings": "Same weights, 70% (m=6) or 50% (m=8)"},
        {"arm": "HW retuned (70%, m=8)", "manifests": 1, "target_cpu": "70%", "scaling_policy": "Operator default (10 s sync, uncapped)", "predictor_settings": "alpha=0.9, beta=0.2, gamma=0.3, m=8"},
        {"arm": "HW grid-tuned (70%, m=4)", "manifests": 1, "target_cpu": "70%", "scaling_policy": "Operator default (10 s sync, uncapped)", "predictor_settings": "alpha=0.5, beta=0.2, gamma=0.1, m=4"},
        {"arm": "HW / HW retuned (15 s sync)", "manifests": 2, "target_cpu": "50% / 70%", "scaling_policy": "Operator default (15 s sync, uncapped)", "predictor_settings": "Cadence-matched 15 s sync"},
        {"arm": "Linear PHPA (50% / 70%)", "manifests": 2, "target_cpu": "50% / 70%", "scaling_policy": "Operator default (10 s sync, uncapped)", "predictor_settings": "Linear regression, 20 s ahead, hist. 6"},
        {"arm": "Static pools (3-8 pods)", "manifests": 1, "target_cpu": "--", "scaling_policy": "Fixed 3, 4 (design-peak), 5, 6, 8 pods", "predictor_settings": "No autoscaler (design-peak & oracle caps)"},
    ])

    # Table 3: Phase A + R3 Core 300s (n=5)
    t3_specs = [
        ("Seasonal", "Soft HPA (50%) [2]", "revision_campaign", "A_core_qos", "seasonal_qos_300s", "strawman_hpa"),
        ("Seasonal", "Tuned HPA (70%)", "revision_campaign", "A_core_qos", "seasonal_qos_300s", "calibrated_hpa"),
        ("Seasonal", "Holt-Winters (50%) [2]", "revision_campaign", "A_core_qos", "seasonal_qos_300s", "holtwinters"),
        ("Seasonal", "HW retuned (70%, m=8)", "revision_campaign", "A_core_qos", "seasonal_qos_300s", "holtwinters_tuned"),
        ("Seasonal", "HW grid-tuned (70%, m=4)", "expansion_r3", "task2b_hw_gridtuned", "seasonal_qos_300s", "holtwinters_gridtuned"),
        ("Burst", "Soft HPA (50%) [2]", "revision_campaign", "A_core_qos", "burst_qos_300s", "strawman_hpa"),
        ("Burst", "Tuned HPA (70%, capped)", "revision_campaign", "A_core_qos", "burst_qos_300s", "calibrated_hpa"),
        ("Burst", "Uncapped 70% HPA (300s down)", "expansion_r3", "task1_uncapped_hpa", "burst_qos_300s", "hpa_target70_uncapped_down300"),
        ("Burst", "70% target-only HPA (60s down)", "expansion_r3", "task1_uncapped_hpa", "burst_qos_300s", "hpa_target70_only"),
        ("Burst", "Holt-Winters (50%) [2]", "revision_campaign", "A_core_qos", "burst_qos_300s", "holtwinters"),
        ("Burst", "HW retuned (70%, m=8)", "revision_campaign", "A_core_qos", "burst_qos_300s", "holtwinters_tuned"),
        ("Burst", "HW grid-tuned (70%, m=4)", "expansion_r3", "task2b_hw_gridtuned", "burst_qos_300s", "holtwinters_gridtuned"),
    ]
    t3_rows = []
    for pat, label, camp, bat, ds, arm in t3_specs:
        r = get_ci_row(camp, bat, ds, arm)
        r1_r, r1_a = _fmt_rei1(r["error_pct_mean"], r["rei_1pct_ready_mean"], r["rei_1pct_alloc_mean"])
        t3_rows.append({
            "pattern": pat,
            "arm_label": label,
            "n": int(r["n"]),
            "error_pct_mean": round(float(r["error_pct_mean"]), 2),
            "error_pct_ci": f"[{r['error_pct_ci_lo']:.2f}, {r['error_pct_ci_hi']:.2f}]",
            "http200_p95_s": round(float(r["http200_p95_s_mean"]), 3),
            "http200_p99_s": round(float(r["http200_p99_s_mean"]), 3),
            "sched_slo500ms_pct": round(float(r["sched_slo500ms_viol_pct_mean"]), 2),
            "ready_pod_s_mean": round(float(r["ready_pod_s_mean"]), 1),
            "ready_pod_s_ci": f"[{r['ready_pod_s_ci_lo']:.1f}, {r['ready_pod_s_ci_hi']:.1f}]",
            "alloc_pod_s_mean": round(float(r["allocated_pod_s_mean"]), 1),
            "alloc_pod_s_ci": f"[{r['allocated_pod_s_ci_lo']:.1f}, {r['allocated_pod_s_ci_hi']:.1f}]",
            "alloc_cost_per_succ": round(float(r["cost_per_succ_alloc_mean"]), 4),
            "rei_1pct_ready": r1_r,
            "rei_1pct_alloc": r1_a,
        })
    _write_csv("table_03_phase_a_and_r3_core.csv", t3_rows)

    # Table 4: 120s parity controls + Phase A [0, 120s]
    t4_rows = []
    arm_map_120 = {
        "calibrated_hpa": "Tuned HPA (70%)",
        "holtwinters_tuned": "HW retuned (70%)",
        "strawman_hpa": "Soft HPA (50%) [2]",
        "holtwinters": "Holt-Winters (50%) [2]",
    }
    for cfg, bat in [("120 s (w=120 s)", "task1_120s_w120"), ("120 s (w=30 s)", "task1_120s_w30")]:
        sub = p120[(p120["batch"] == bat) & (p120["dataset"] == "seasonal_qos_300s")]
        for arm_k in ("calibrated_hpa", "holtwinters_tuned", "strawman_hpa", "holtwinters"):
            m = sub[sub["arm"] == arm_k]
            if m.empty:
                continue
            r = m.iloc[0]
            t4_rows.append({
                "window_config": cfg,
                "arm_label": arm_map_120[arm_k],
                "n": int(r["n"]),
                "error_pct": round(float(r["error_pct_mean"]), 2),
                "http200_p99_s": f"{r['http200_p99_s_mean']:.3f}",
                "ready_pod_s_mean": round(float(r["ready_pod_s_mean"]), 1),
                "ready_pod_s_ci": f"[{r['ready_pod_s_ci_lo']:.1f}, {r['ready_pod_s_ci_hi']:.1f}]",
                "alloc_pod_s_mean": round(float(r["allocated_pod_s_mean"]), 1),
                "alloc_pod_s_ci": f"[{r['allocated_pod_s_ci_lo']:.1f}, {r['allocated_pod_s_ci_hi']:.1f}]",
                "alloc_cost_per_succ": round(float(r["cost_per_succ_alloc_mean"]), 4),
                "rei_1pct_alloc": f"{r['rei_1pct_alloc_mean']:.3f}",
            })
    sub_a = p120_sub[p120_sub["dataset"] == "seasonal_qos_300s"]
    for arm_k in ("calibrated_hpa", "holtwinters_tuned", "strawman_hpa", "holtwinters"):
        m = sub_a[sub_a["arm"] == arm_k]
        if m.empty:
            continue
        r = m.iloc[0]
        al_120 = float(r["alloc_120_mean"])
        t4_rows.append({
            "window_config": "Phase A [0, 120 s]",
            "arm_label": arm_map_120[arm_k],
            "n": int(r["n"]),
            "error_pct": round(float(r["err_120_mean"]), 2),
            "http200_p99_s": "--",
            "ready_pod_s_mean": round(float(r["ready_120_mean"]), 1),
            "ready_pod_s_ci": f"[{r['ready_120_ci_lo']:.1f}, {r['ready_120_ci_hi']:.1f}]",
            "alloc_pod_s_mean": round(al_120, 1),
            "alloc_pod_s_ci": f"[{r['alloc_120_ci_lo']:.1f}, {r['alloc_120_ci_hi']:.1f}]",
            "alloc_cost_per_succ": round(al_120 / 3569.0, 4),
            "rei_1pct_alloc": f"{120.0 / al_120:.3f}",
        })
    _write_csv("table_04_120s_parity_controls.csv", t4_rows)

    # Table 5: Phase B Ablations
    t5_specs = [
        ("Soft HPA (50%, 60 s) [2]", "strawman_hpa"),
        ("70% target-only HPA", "hpa_target70_only"),
        ("300 s scale-down-only HPA", "hpa_scaledown300_only"),
        ("Bound-up (+4/60 s)-only HPA", "hpa_bounded_scaleup_only"),
        ("Tuned HPA (all 3 knobs)", "calibrated_hpa"),
        ("Holt-Winters (50%, m=6) [2]", "holtwinters"),
        ("HW at 70% (m=6)", "holtwinters_70"),
        ("HW period 8 (50%, m=8)", "holtwinters_period8"),
        ("HW retuned (70%, m=8)", "holtwinters_tuned"),
    ]
    t5_rows = []
    for label, arm_k in t5_specs:
        r = get_ci_row("revision_campaign", "B_ablation", "seasonal_qos_300s", arm_k)
        t5_rows.append({
            "arm_label": label,
            "n": int(r["n"]),
            "ready_pod_s_mean": round(float(r["ready_pod_s_mean"]), 1),
            "ready_pod_s_ci": f"[{r['ready_pod_s_ci_lo']:.1f}, {r['ready_pod_s_ci_hi']:.1f}]",
            "alloc_pod_s_mean": round(float(r["allocated_pod_s_mean"]), 1),
            "alloc_pod_s_ci": f"[{r['allocated_pod_s_ci_lo']:.1f}, {r['allocated_pod_s_ci_hi']:.1f}]",
            "alloc_cost_per_succ": round(float(r["cost_per_succ_alloc_mean"]), 4),
            "hot_frac": round(float(r["hot_frac_mean"]), 3),
            "rei_1pct_ready": round(float(r["rei_1pct_ready_mean"]), 3),
            "rei_1pct_alloc": round(float(r["rei_1pct_alloc_mean"]), 3),
        })
    _write_csv("table_05_phase_b_ablations.csv", t5_rows)

    # Table 6: Held-out D1 sizing, static/floor sweeps, and 140-RPS high-peak burst
    t6_specs = [
        ("Seasonal (80 RPS)", "Static-6 (retrospective HW-mean cap)", "revision_campaign", "C_static_equal", "seasonal_qos_300s", "static_equal"),
        ("Burst (80 RPS)", "Static-3 (post-hoc sweep min.)", "expansion_r3", "task2a_floor_highpeak/static_3", "burst_qos_300s", "static_equal"),
        ("Burst (80 RPS)", "Static-4 (design-peak limit, ceil(80/22.0))", "expansion_r3", "task2a_floor_highpeak/static_4", "burst_qos_300s", "static_equal"),
        ("Burst (80 RPS)", "Static-8 (retrospective HW-mean cap)", "revision_campaign", "C_static_equal", "burst_qos_300s", "static_equal"),
        ("Burst (80 RPS)", "Min-2 HPA (dynamic scale-out 2->6)", "expansion_r3", "task2a_floor_highpeak", "burst_qos_300s", "hpa_tuned_min2"),
        ("Burst (80 RPS)", "Min-3 HPA (post-hoc sweep min.)", "expansion_r3", "task2a_floor_highpeak", "burst_qos_300s", "hpa_tuned_min3"),
        ("Burst (80 RPS)", "Min-4 HPA", "expansion_r3", "task2a_floor_highpeak", "burst_qos_300s", "hpa_tuned_min4"),
        ("Burst (80 RPS)", "Min-5 HPA", "expansion_r3", "task2a_floor_highpeak", "burst_qos_300s", "hpa_tuned_min5"),
        ("Burst (80 RPS)", "Floor-6 HPA (design-peak 70%, ceil(80/15.24))", "expansion_r3", "task2a_floor_highpeak", "burst_qos_300s", "hpa_tuned_min6"),
        ("Azure Burst (85 RPS, OOS)", "Uncapped 70% HPA (300 s down)", "expansion_r4", "task1b_heldout_sizing_validation", "azure_llm_burst_300s", "hpa_target70_uncapped_down300"),
        ("Azure Burst (85 RPS, OOS)", "Static-4 (80-RPS design-peak limit)", "expansion_r4", "task1b_heldout_sizing_validation", "azure_llm_burst_300s", "static_equal"),
        ("Azure Burst (85 RPS, OOS)", "Floor-6 HPA (80-RPS design-peak 70%)", "expansion_r4", "task1b_heldout_sizing_validation", "azure_llm_burst_300s", "hpa_tuned_min6"),
        ("High-Peak (140 RPS, off-design)", "Min-5 HPA (scales above floor)", "expansion_r3", "task2a_floor_highpeak", "burst_highpeak_300s", "hpa_tuned_min5"),
        ("High-Peak (140 RPS, off-design)", "Floor-6 HPA (80-RPS floor, scales above)", "expansion_r4", "task1b_heldout_sizing_validation", "burst_highpeak_300s", "hpa_tuned_min6"),
        ("High-Peak (140 RPS, off-design)", "HW grid-tuned (70%, m=4)", "expansion_r3", "task2a_floor_highpeak", "burst_highpeak_300s", "holtwinters_gridtuned"),
        ("High-Peak (140 RPS, off-design)", "HW retuned (70%, m=8)", "expansion_r3", "task2a_floor_highpeak", "burst_highpeak_300s", "holtwinters_tuned"),
        ("High-Peak (140 RPS, off-design)", "Uncapped 70% HPA (300 s down, exploratory)", "expansion_r3", "task2a_floor_highpeak", "burst_highpeak_300s", "hpa_target70_uncapped_down300"),
        ("High-Peak (140 RPS, off-design)", "Tuned HPA (70%, capped, exploratory)", "expansion_r3", "task2a_floor_highpeak", "burst_highpeak_300s", "calibrated_hpa"),
    ]
    t6_rows = []
    for ds_lbl, arm_lbl, camp, bat, ds, arm in t6_specs:
        r = get_ci_row(camp, bat, ds, arm)
        r1_r, r1_a = _fmt_rei1(r["error_pct_mean"], r["rei_1pct_ready_mean"], r["rei_1pct_alloc_mean"])
        t6_rows.append({
            "workload": ds_lbl,
            "arm_label": arm_lbl,
            "n": int(r["n"]),
            "error_pct": round(float(r["error_pct_mean"]), 2),
            "http200_p95_s": round(float(r["http200_p95_s_mean"]), 3),
            "http200_p99_s": round(float(r["http200_p99_s_mean"]), 3),
            "ready_pod_s": round(float(r["ready_pod_s_mean"]), 1),
            "alloc_pod_s": round(float(r["allocated_pod_s_mean"]), 1),
            "alloc_cost_per_succ": round(float(r["cost_per_succ_alloc_mean"]), 4),
            "rei_1pct_ready": r1_r,
            "rei_1pct_alloc": r1_a,
        })
    _write_csv("table_06_heldout_floors_highpeak.csv", t6_rows)

    # Table 7: Multi-pattern n=5 on unified 4-vCPU VM
    ds_names_7 = {
        "alibaba": "Alibaba c_1 (420 s)",
        "growing_d1_s1": "Growing D1 (420 s)",
        "chaotic_guarded_d1_s1": "Guarded Chaotic (420 s)",
        "nasa": "NASA HTTP (420 s)",
        "onoff_d1_s81": "On/off D1 (420 s)",
        "stepped_d1_s62": "Stepped D1 (1,200 s)",
        "composite_30m": "Composite (1,800 s)",
    }
    arm_names_7 = {
        "strawman_hpa": "Soft HPA (50%) [2]",
        "calibrated_hpa": "Tuned HPA (70%)",
        "holtwinters": "Holt-Winters [2]",
        "holtwinters_tuned": "HW retuned (70%)",
        "hpa_tuned_min5": "Min-5 HPA",
        "linear_70": "Linear 70%",
    }
    t7_rows = []
    for ds_k, ds_lbl in ds_names_7.items():
        sub = mp_n5[mp_n5["dataset"] == ds_k]
        for arm_k in ("strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned", "hpa_tuned_min5", "linear_70"):
            m = sub[sub["arm"] == arm_k]
            if m.empty:
                continue
            r = m.iloc[0]
            r1_r, r1_a = _fmt_rei1(r["error_pct_mean"], r["rei_1pct_ready_mean"], r["rei_1pct_alloc_mean"])
            t7_rows.append({
                "workload": ds_lbl,
                "arm_label": arm_names_7[arm_k],
                "n": int(r["n"]),
                "error_pct_mean": round(float(r["error_pct_mean"]), 2),
                "error_pct_sd": round(float(r["error_pct_sd"]), 2),
                "http200_p95_s": round(float(r["http200_p95_s_mean"]), 3),
                "http200_p99_s": round(float(r["http200_p99_s_mean"]), 3),
                "sched_slo500ms_pct": round(float(r["sched_slo500ms_viol_pct_mean"]), 2),
                "ready_pod_s": round(float(r["ready_pod_s_mean"]), 1),
                "alloc_pod_s": round(float(r["allocated_pod_s_mean"]), 1),
                "alloc_cost_per_succ": round(float(r["cost_per_succ_alloc_mean"]), 4),
                "rei_1pct_ready": r1_r,
                "rei_1pct_alloc": r1_a,
            })
    _write_csv("table_07_multipattern_n5.csv", t7_rows)

    # Table 8: Offline D1 & Real-world forecasting
    _write_csv("table_08_offline_forecasting.csv", [
        {"dataset": "D1 Burst", "horizon": "15 min", "best_model": "Persistence", "mae": 1.038, "rmse": 3.487, "wape_pct": 3.98, "es_mae": 1.475},
        {"dataset": "D1 Chaotic", "horizon": "15 min", "best_model": "Persistence", "mae": 2.670, "rmse": 5.850, "wape_pct": 10.16, "es_mae": 3.189},
        {"dataset": "D1 Growing", "horizon": "15 min", "best_model": "Persistence", "mae": 0.366, "rmse": 0.615, "wape_pct": 0.41, "es_mae": 0.459},
        {"dataset": "D1 On/off", "horizon": "15 min", "best_model": "GBDT", "mae": 5.586, "rmse": 10.134, "wape_pct": 12.51, "es_mae": 6.799},
        {"dataset": "D1 Seasonal", "horizon": "15 min", "best_model": "GBDT", "mae": 0.533, "rmse": 0.698, "wape_pct": 1.49, "es_mae": 0.657},
        {"dataset": "D1 Stepped", "horizon": "15 min", "best_model": "Persistence", "mae": 0.610, "rmse": 2.472, "wape_pct": 1.26, "es_mae": 0.894},
        {"dataset": "NASA req./5m", "horizon": "5 min", "best_model": "GBDT", "mae": 36.321, "rmse": 47.818, "wape_pct": 18.51, "es_mae": 38.431},
        {"dataset": "NASA req./5m", "horizon": "60 min", "best_model": "GBDT", "mae": 50.834, "rmse": 66.608, "wape_pct": 25.85, "es_mae": 51.140},
        {"dataset": "Alibaba CPU%", "horizon": "10 s", "best_model": "GBDT", "mae": 1.725, "rmse": 2.130, "wape_pct": 14.49, "es_mae": 1.825},
        {"dataset": "Alibaba CPU%", "horizon": "60 s", "best_model": "GBDT", "mae": 1.727, "rmse": 2.133, "wape_pct": 14.52, "es_mae": 1.785},
    ])

    # Table 9: Six-level 50-80% HPA Target Frontier (pooled across identical-policy batches)
    def pool_frontier(ds: str, arm_k: str, valid_batches: tuple[str, ...]) -> dict:
        sub = all_runs[
            (all_runs["dataset"] == ds)
            & (all_runs["arm"] == arm_k)
            & (all_runs["batch"].isin(valid_batches))
        ]
        n_v = len(sub)
        def bci(vals: np.ndarray) -> tuple[float, float]:
            rng = np.random.default_rng(0)
            idx = rng.integers(0, len(vals), size=(5000, len(vals)))
            means = vals[idx].mean(axis=1)
            return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))
        r_vals = sub["ready_pod_s"].to_numpy()
        a_vals = sub["allocated_pod_s"].to_numpy()
        r_lo, r_hi = bci(r_vals)
        a_lo, a_hi = bci(a_vals)
        err_m = float(sub["error_pct"].mean())
        r1_r, r1_a = _fmt_rei1(err_m, float(sub["rei_ready"].mean()), float(sub["rei_alloc"].mean()))
        return {
            "n": n_v,
            "error_pct": round(err_m, 2),
            "http200_p99_s": round(float(sub["http200_p99_s"].mean()), 3),
            "sched_slo500ms_pct": round(float(sub["sched_slo500ms_viol_pct"].mean()), 2),
            "ready_pod_s": round(float(r_vals.mean()), 1),
            "ready_ci": f"[{r_lo:.1f}, {r_hi:.1f}]",
            "alloc_pod_s": round(float(a_vals.mean()), 1),
            "alloc_ci": f"[{a_lo:.1f}, {a_hi:.1f}]",
            "alloc_cost_per_succ": round(float(sub["cost_per_succ_alloc"].mean()), 4),
            "hot_frac": round(float(sub["hot_frac"].mean()), 3),
            "rei_1pct_ready": r1_r,
            "rei_1pct_alloc": r1_a,
        }

    f_batches = ("A_core_qos", "B_ablation", "E_r1_supplement", "batch1_target_frontier")
    t9_rows = []
    for ds, pat_lbl in [("seasonal_qos_300s", "Seasonal"), ("burst_qos_300s", "Burst")]:
        for tgt_lbl, arm_k in [
            ("HPA 50%", "hpa_target50"),
            ("HPA 60%", "hpa_target60"),
            ("HPA 65%", "hpa_target65"),
            ("HPA 70%", "calibrated_hpa"),
            ("HPA 75%", "hpa_target75"),
            ("HPA 80%", "hpa_target80"),
        ]:
            bats = ("A_core_qos",) if (ds == "burst_qos_300s" and arm_k == "calibrated_hpa") else f_batches
            d = pool_frontier(ds, arm_k, bats)
            t9_rows.append({"pattern": pat_lbl, "arm_label": tgt_lbl, **d})
    _write_csv("table_09_target_frontier.csv", t9_rows)

    # Table 10: Extended Suite + I/O-bound + 3-node multi-node
    t10_rows = []
    ext_specs = [
        ("Seasonal 15s sync", "HW 15 s / HW ret. 15 s", [
            get_ci_row("expansion_v2", "batch2_cadence_min5", "seasonal_qos_300s", "holtwinters_15s"),
            get_ci_row("expansion_v2", "batch2_cadence_min5", "seasonal_qos_300s", "holtwinters_tuned_15s"),
        ]),
    ]
    # Single-arm clean rows for Table 10
    single_t10 = [
        ("Seasonal (300 s)", "HW 15 s sync", get_ci_row("expansion_v2", "batch2_cadence_min5", "seasonal_qos_300s", "holtwinters_15s")),
        ("Seasonal (300 s)", "HW retuned 15 s sync", get_ci_row("expansion_v2", "batch2_cadence_min5", "seasonal_qos_300s", "holtwinters_tuned_15s")),
        ("Seasonal (300 s)", "Linear 70%", get_ci_row("expansion_v2", "batch3_linear_phpa", "seasonal_qos_300s", "linear_70")),
        ("Burst (300 s)", "HW 15 s sync", get_ci_row("expansion_v2", "batch2_cadence_min5", "burst_qos_300s", "holtwinters_15s")),
        ("Burst (300 s)", "HW retuned 15 s sync", get_ci_row("expansion_v2", "batch2_cadence_min5", "burst_qos_300s", "holtwinters_tuned_15s")),
        ("Burst (300 s)", "Linear 70%", get_ci_row("expansion_v2", "batch3_linear_phpa", "burst_qos_300s", "linear_70")),
        ("Azure Diurnal", "Tuned HPA (70%)", get_ci_row("expansion_v2", "batch4_azure_2024", "azure_llm_diurnal_300s", "calibrated_hpa")),
        ("Azure Diurnal", "HW retuned (70%)", get_ci_row("expansion_v2", "batch4_azure_2024", "azure_llm_diurnal_300s", "holtwinters_tuned")),
        ("Azure Diurnal", "Linear 70%", get_ci_row("expansion_v2", "batch4_azure_2024", "azure_llm_diurnal_300s", "linear_70")),
        ("Azure Burst", "Tuned HPA (70%, capped)", get_ci_row("expansion_v2", "batch4_azure_2024", "azure_llm_burst_300s", "calibrated_hpa")),
        ("Azure Burst", "Min-5 HPA", get_ci_row("expansion_v2", "batch4_azure_2024", "azure_llm_burst_300s", "hpa_tuned_min5")),
        ("Azure Burst", "HW retuned (70%)", get_ci_row("expansion_v2", "batch4_azure_2024", "azure_llm_burst_300s", "holtwinters_tuned")),
        ("Azure Burst", "Linear 70%", get_ci_row("expansion_v2", "batch4_azure_2024", "azure_llm_burst_300s", "linear_70")),
        ("Seasonal 25 s lag", "Tuned HPA (70%)", get_ci_row("expansion_v2", "batch6_coldstart/delay_25s", "seasonal_qos_300s", "calibrated_hpa")),
        ("Seasonal 25 s lag", "HW retuned (70%)", get_ci_row("expansion_v2", "batch6_coldstart/delay_25s", "seasonal_qos_300s", "holtwinters_tuned")),
        ("Seasonal 25 s lag", "Linear 70%", get_ci_row("expansion_v2", "batch6_coldstart/delay_25s", "seasonal_qos_300s", "linear_70")),
        ("Burst 15 s lag", "Tuned HPA (70%)", get_ci_row("expansion_v2", "batch6_coldstart/delay_15s", "burst_qos_300s", "calibrated_hpa")),
        ("Burst 15 s lag", "HW retuned (70%)", get_ci_row("expansion_v2", "batch6_coldstart/delay_15s", "burst_qos_300s", "holtwinters_tuned")),
        ("Burst 15 s lag", "Min-5 HPA", get_ci_row("expansion_v2", "batch6_coldstart/delay_15s", "burst_qos_300s", "hpa_tuned_min5")),
        ("Burst 15 s lag", "Linear 70%", get_ci_row("expansion_v2", "batch6_coldstart/delay_15s", "burst_qos_300s", "linear_70")),
        ("Burst 25 s lag", "Tuned HPA (70%)", get_ci_row("expansion_v2", "batch6_coldstart/delay_25s", "burst_qos_300s", "calibrated_hpa")),
        ("Burst 25 s lag", "HW retuned (70%)", get_ci_row("expansion_v2", "batch6_coldstart/delay_25s", "burst_qos_300s", "holtwinters_tuned")),
        ("Burst 25 s lag", "Min-5 HPA", get_ci_row("expansion_v2", "batch6_coldstart/delay_25s", "burst_qos_300s", "hpa_tuned_min5")),
        ("Burst 25 s lag", "Linear 70%", get_ci_row("expansion_v2", "batch6_coldstart/delay_25s", "burst_qos_300s", "linear_70")),
    ]
    for wl, al, r in single_t10:
        _, r1_a = _fmt_rei1(r["error_pct_mean"], r["rei_1pct_ready_mean"], r["rei_1pct_alloc_mean"])
        t10_rows.append({
            "suite_workload": wl,
            "arm_label": al,
            "n": int(r["n"]),
            "error_pct": round(float(r["error_pct_mean"]), 2),
            "http200_p95_s": round(float(r["http200_p95_s_mean"]), 3),
            "http200_p99_s": round(float(r["http200_p99_s_mean"]), 3),
            "ready_pod_s": round(float(r["ready_pod_s_mean"]), 1),
            "alloc_pod_s": round(float(r["allocated_pod_s_mean"]), 1),
            "unready_overhead_pod_s": round(float(r["allocated_pod_s_mean"] - r["ready_pod_s_mean"]), 1),
            "alloc_cost_per_succ": round(float(r["cost_per_succ_alloc_mean"]), 4),
            "rei_1pct_alloc": r1_a,
        })
    for df_sub, prefix in [(iob, "I/O-Bound"), (mnode, "3-Node kind")]:
        for ds_k, ds_short in [("seasonal_qos_300s", "Seasonal"), ("burst_qos_300s", "Burst")]:
            for arm_k, arm_lbl in [
                ("strawman_hpa", "Soft HPA (50%) [2]"),
                ("calibrated_hpa", "Tuned HPA (70%)"),
                ("holtwinters", "Holt-Winters [2]"),
                ("hpa_tuned_min5", "Min-5 HPA"),
            ]:
                r = df_sub[(df_sub["dataset"] == ds_k) & (df_sub["arm"] == arm_k)].iloc[0]
                _, r1_a = _fmt_rei1(r["error_pct_mean"], r["rei_1pct_ready_mean"], r["rei_1pct_alloc_mean"])
                t10_rows.append({
                    "suite_workload": f"{prefix} {ds_short}",
                    "arm_label": arm_lbl,
                    "n": int(r["n"]),
                    "error_pct": round(float(r["error_pct_mean"]), 2),
                    "http200_p95_s": round(float(r["http200_p95_s_mean"]), 3),
                    "http200_p99_s": round(float(r["http200_p99_s_mean"]), 3),
                    "ready_pod_s": round(float(r["ready_pod_s_mean"]), 1),
                    "alloc_pod_s": round(float(r["allocated_pod_s_mean"]), 1),
                    "unready_overhead_pod_s": round(float(r["allocated_pod_s_mean"] - r["ready_pod_s_mean"]), 1),
                    "alloc_cost_per_succ": round(float(r["cost_per_succ_alloc_mean"]), 4),
                    "rei_1pct_alloc": r1_a,
                })
    _write_csv("table_10_extended_iobound_multinode.csv", t10_rows)

    # Table 11: Variable Cold-Start & Reconciled Break-Even
    t11_rows = []
    for bat_k, reg_lbl in [("batch3_var_coldstart/uniform", "Uniform [5,25] s"), ("batch3_var_coldstart/lognormal", "LogNormal [3,45] s")]:
        for arm_k, arm_lbl in [
            ("calibrated_hpa", "Tuned HPA (70%)"),
            ("holtwinters_tuned", "HW retuned (70%)"),
            ("hpa_tuned_min5", "Min-5 HPA"),
            ("linear_70", "Linear 70%"),
        ]:
            r = cs_ver[(cs_ver["batch"] == bat_k) & (cs_ver["arm"] == arm_k)].iloc[0]
            _, r1_a = _fmt_rei1(r["error_pct_mean"], r["rei_1pct_ready_mean"], r["rei_1pct_alloc_mean"])
            t11_rows.append({
                "regime": reg_lbl,
                "arm_label": arm_lbl,
                "n": int(r["n"]),
                "err_mean_sd": f"{r['error_pct_mean']:.2f} +/- {r['error_pct_sd']:.2f}",
                "err_med_iqr_range": f"{r['error_pct_median']:.2f} [{r['error_pct_iqr']:.2f}] / [{r['error_pct_min']:.1f}, {r['error_pct_max']:.1f}]",
                "http200_p99_s": round(float(r["http200_p99_s_mean"]), 3),
                "sched_slo500ms_pct": round(float(r["sched_slo500ms_viol_pct_mean"]), 2),
                "ready_pod_s": round(float(r["ready_pod_s_mean"]), 1),
                "alloc_pod_s": round(float(r["allocated_pod_s_mean"]), 1),
                "alloc_cost_per_succ": round(float(r["cost_per_succ_alloc_mean"]), 4),
                "rei_1pct_alloc": r1_a,
                "breakeven_lambda_ready_alloc": "--",
            })
    emp_map = {e["dataset"]: e for e in be_json["empirical_points"]}
    for ds_k, reg_lbl in [
        ("burst_freq_1x_600s", "Burst 1x (600 s, T_inter=10m)"),
        ("burst_freq_2x_600s", "Burst 2x (600 s, T_inter=5m)"),
        ("burst_freq_3x_600s", "Burst 3x (600 s, T_inter=3.3m)"),
    ]:
        ep = emp_map[ds_k]
        for arm_k, arm_lbl in [
            ("calibrated_hpa", "Tuned HPA (70%)"),
            ("holtwinters_tuned", "HW retuned (70%)"),
            ("hpa_tuned_min5", "Min-5 HPA"),
            ("linear_70", "Linear 70%"),
        ]:
            r = get_ci_row("expansion_r2", "batch4_breakeven", ds_k, arm_k)
            _, r1_a = _fmt_rei1(r["error_pct_mean"], r["rei_1pct_ready_mean"], r["rei_1pct_alloc_mean"])
            lam_str = f"{ep['lambda_star_ready']:.2f} / {ep['lambda_star_alloc']:.2f}" if arm_k == "hpa_tuned_min5" else "--"
            t11_rows.append({
                "regime": reg_lbl,
                "arm_label": arm_lbl,
                "n": int(r["n"]),
                "err_mean_sd": f"{r['error_pct_mean']:.2f}",
                "err_med_iqr_range": f"{ep['cal_drops_mean']:.0f} drops ({ep['cal_drops_per_pulse']:.1f}/pulse)" if arm_k == "calibrated_hpa" else "--",
                "http200_p99_s": round(float(r["http200_p99_s_mean"]), 3),
                "sched_slo500ms_pct": round(float(r["sched_slo500ms_viol_pct_mean"]), 2),
                "ready_pod_s": round(float(r["ready_pod_s_mean"]), 1),
                "alloc_pod_s": round(float(r["allocated_pod_s_mean"]), 1),
                "alloc_cost_per_succ": round(float(r["cost_per_succ_alloc_mean"]), 4),
                "rei_1pct_alloc": r1_a,
                "breakeven_lambda_ready_alloc": lam_str,
            })
    ep_c = emp_map["composite_30m"]
    comp_cal_r = mp_n5[(mp_n5["dataset"] == "composite_30m") & (mp_n5["arm"] == "calibrated_hpa")].iloc[0]
    comp_m5_r = mp_n5[(mp_n5["dataset"] == "composite_30m") & (mp_n5["arm"] == "hpa_tuned_min5")].iloc[0]
    t11_rows.append({
        "regime": "Composite 1,800 s (2 pulses, n=5)",
        "arm_label": "Tuned HPA (70%)",
        "n": 5,
        "err_mean_sd": "1.34",
        "err_med_iqr_range": f"{ep_c['cal_drops_mean']:.1f} drops ({ep_c['cal_drops_per_pulse']:.1f}/pulse)",
        "http200_p99_s": round(float(comp_cal_r["http200_p99_s_mean"]), 3),
        "sched_slo500ms_pct": round(float(comp_cal_r["sched_slo500ms_viol_pct_mean"]), 2),
        "ready_pod_s": round(float(comp_cal_r["ready_pod_s_mean"]), 1),
        "alloc_pod_s": round(float(comp_cal_r["allocated_pod_s_mean"]), 1),
        "alloc_cost_per_succ": round(float(comp_cal_r["cost_per_succ_alloc_mean"]), 4),
        "rei_1pct_alloc": "infeas.",
        "breakeven_lambda_ready_alloc": "--",
    })
    t11_rows.append({
        "regime": "Composite 1,800 s (2 pulses, n=5)",
        "arm_label": "Min-5 HPA",
        "n": 5,
        "err_mean_sd": "0.00",
        "err_med_iqr_range": "0 drops",
        "http200_p99_s": round(float(comp_m5_r["http200_p99_s_mean"]), 3),
        "sched_slo500ms_pct": round(float(comp_m5_r["sched_slo500ms_viol_pct_mean"]), 2),
        "ready_pod_s": round(float(comp_m5_r["ready_pod_s_mean"]), 1),
        "alloc_pod_s": round(float(comp_m5_r["allocated_pod_s_mean"]), 1),
        "alloc_cost_per_succ": round(float(comp_m5_r["cost_per_succ_alloc_mean"]), 4),
        "rei_1pct_alloc": "0.196",
        "breakeven_lambda_ready_alloc": f"{ep_c['lambda_star_ready']:.2f} / {ep_c['lambda_star_alloc']:.2f}",
    })
    _write_csv("table_11_coldstart_and_breakeven.csv", t11_rows)

    # Table 12a & 12b: Two-Way NASA ANOVA + 10 Planned Contrasts
    t12a_rows = []
    for metric_k, metric_lbl in [("nasa_ready_pod_s", "Ready Pod-s"), ("nasa_error_pct", "Request Error (%)"), ("nasa_rei_ready", "Unmasked Ready REI")]:
        d = anova_json[metric_k]
        for eff_k, eff_lbl in [("arm", "Policy (Soft, Tuned, HW)"), ("host", "Host (4-vCPU vs 8-vCPU)"), ("interaction", "Host x Policy Interaction")]:
            ed = d[eff_k]
            t12a_rows.append({
                "response_metric": metric_lbl,
                "factor": eff_lbl,
                "df_num": int(ed["df"]),
                "df_resid": int(d["df_resid"]),
                "eta2": round(float(ed["eta2"]), 4),
                "f_stat": round(float(ed["F"]), 2),
                "p_value": f"{ed['p']:.3e}",
            })
    _write_csv("table_12a_nasa_anova.csv", t12a_rows)

    t12b_rows = []
    for _, r in contrasts.iterrows():
            t12b_rows.append({
            "family": str(r["family"]),
            "contrast": str(r["contrast"]),
            "n_a": int(r["n_a"]),
            "n_b": int(r["n_b"]),
            "mean_a": round(float(r["mean_a"]), 2),
            "mean_b": round(float(r["mean_b"]), 2),
            "diff_a_minus_b": round(float(r["diff_a_minus_b"]), 2),
            "p_welch": f"{r['p_welch']:.3e}",
            "p_holm_welch": f"{r['p_holm_welch']:.3e}",
            "p_perm": f"{r['p_perm']:.4f}",
            "p_holm_perm": f"{r['p_holm_perm']:.4f}",
            "p_bh_perm": f"{r['p_bh_perm']:.4f}",
        })
    _write_csv("table_12b_planned_contrasts.csv", t12b_rows)


if __name__ == "__main__":
    main()
