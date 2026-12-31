#!/usr/bin/env python3
"""Generate publication-grade 2-panel R2/R4 figure:
  (a) Variable Cold-Start burst error distributions (Uniform [5,25]s vs LogNormal [3,45]s, n=5-10)
  (b) Out-of-sample 1x-calibrated Break-Even Burst Inter-Arrival Curve T*(lambda)
      with sensitivity band Delta r_quiet in [1.65, 4.0] pod-s/s and reconciled 30m composite point.
"""
from __future__ import annotations

import csv
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[1]
AN_R4 = REPO / "results" / "live_trace_phase" / "expansion_r4" / "analysis"
OUT_DIR = REPO / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark" / "figures"


def main() -> None:
    plt.rcParams.update({
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.family": "DejaVu Sans",
        "font.size": 8.0,
        "axes.titlesize": 8.8,
        "axes.labelsize": 8.0,
        "xtick.labelsize": 7.4,
        "ytick.labelsize": 7.4,
        "legend.fontsize": 6.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })

    # Load all variable coldstart runs from unified r4_all_runs.csv
    all_runs = list(csv.DictReader((AN_R4 / "r4_all_runs.csv").open(encoding="utf-8")))
    uni_data = {a: [] for a in ("calibrated_hpa", "holtwinters_tuned", "hpa_tuned_min5", "linear_70")}
    log_data = {a: [] for a in ("calibrated_hpa", "holtwinters_tuned", "hpa_tuned_min5", "linear_70")}
    for r in all_runs:
        batch = (r.get("batch") or "").lower()
        arm = r.get("arm", "")
        if arm not in uni_data or not batch.startswith("batch3_var_coldstart"):
            continue
        if "uniform" in batch:
            uni_data[arm].append(float(r["error_pct"]))
        elif "lognormal" in batch:
            log_data[arm].append(float(r["error_pct"]))

    # Load reconciled out-of-sample 1x breakeven summary
    bes = json.loads((AN_R4 / "r4_breakeven_reconciled.json").read_text(encoding="utf-8"))
    oos = bes["oos_1x_calibration"]
    n_drop_oos = float(oos["n_drop_1x_oos"])           # 2133.0
    dp_pulse = float(oos["delta_P_pulse_alloc"])       # 177.5
    dr_emp = float(oos["delta_r_quiet_emp_1x_alloc"])  # 2.159
    dr_low = float(oos["composite_30m_effective_delta_r_alloc"])  # 1.6467
    dr_high = 4.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.15, 2.62), gridspec_kw={"wspace": 0.28})

    # Panel (a): Grouped box + strip plot of Variable Cold-Start Burst Errors
    arm_order = ["calibrated_hpa", "holtwinters_tuned", "hpa_tuned_min5", "linear_70"]
    arm_labels = ["Tuned\n70%", "HW\nretuned", "Min-5\nfloor", "Linear\n70%"]
    x_base = np.arange(len(arm_order))
    offset = 0.17

    c_uni = "#2563EB"
    c_log = "#D97706"
    rng = np.random.default_rng(7)

    for i, arm in enumerate(arm_order):
        for vals, dx, col in [(uni_data[arm], -offset, c_uni), (log_data[arm], +offset, c_log)]:
            if not vals:
                continue
            ax1.boxplot(
                [vals],
                positions=[x_base[i] + dx],
                widths=0.26,
                patch_artist=True,
                showfliers=False,
                medianprops={"color": "#0F172A", "lw": 1.3},
                boxprops={"facecolor": col, "alpha": 0.32, "edgecolor": col, "lw": 1.0},
                whiskerprops={"color": col, "lw": 1.0},
                capprops={"color": col, "lw": 1.0},
            )
            jitter = rng.uniform(-0.055, 0.055, size=len(vals))
            ax1.scatter(
                np.full(len(vals), x_base[i] + dx) + jitter,
                vals,
                color=col,
                s=14,
                alpha=0.85,
                zorder=4,
                edgecolors="white",
                linewidths=0.3,
            )

    ax1.axhline(1.0, color="#DC2626", ls="--", lw=0.9, alpha=0.85)
    ax1.text(3.38, 2.4, "ε=1%", color="#DC2626", fontsize=6.9, fontweight="bold", ha="right", va="bottom")
    ax1.set_xticks(x_base)
    ax1.set_xticklabels(arm_labels)
    ax1.set_ylabel("Burst Error Rate (%)")
    ax1.set_ylim(-2.5, 69)
    ax1.set_title("(a) Variable Cold-Start Burst Errors", fontweight="bold", pad=5)
    ax1.grid(axis="y", color="#E2E8F0", lw=0.6)

    ax1.legend(
        handles=[
            Patch(facecolor=c_uni, edgecolor=c_uni, alpha=0.45, label="Uniform [5, 25] s"),
            Patch(facecolor=c_log, edgecolor=c_log, alpha=0.45, label="LogNormal [3, 45] s"),
        ],
        loc="upper right",
        frameon=True,
        facecolor="white",
        edgecolor="#CBD5E1",
        framealpha=0.92,
    )

    # Panel (b): Out-of-Sample 1x-Calibrated Break-Even Frontier T*(lambda)
    lams = np.linspace(0.06, 4.45, 280)
    net_num = np.maximum(0.0, lams * n_drop_oos - dp_pulse)
    t_emp = (60.0 + net_num / dr_emp) / 60.0
    t_low = (60.0 + net_num / dr_low) / 60.0    # upper T* at dr = 1.65 pod-s/s
    t_high = (60.0 + net_num / dr_high) / 60.0  # lower T* at dr = 4.0 pod-s/s

    # Joint (Delta_r in [1.65, 4.0], Delta_P_pulse in [0, 240]) outer envelope
    t_joint_hi = (60.0 + np.maximum(0.0, lams * n_drop_oos - 0.0) / dr_low) / 60.0
    t_joint_lo = (60.0 + np.maximum(0.0, lams * n_drop_oos - 240.0) / dr_high) / 60.0

    # Pre-warmed multi-regime curve (N_drop = 361.3/pulse, Delta_r_eff = 1.65 pod-s/s)
    n_drop_comp = 361.3
    t_prewarm = (60.0 + np.maximum(0.0, lams * n_drop_comp - dp_pulse) / dr_low) / 60.0

    ax2.fill_between(lams, t_joint_lo, t_joint_hi, color="#DBEAFE", alpha=0.35)
    ax2.fill_between(lams, t_high, t_low, color="#93C5FD", alpha=0.38,
                     label="Joint Δr∈[1.65,4.0], ΔP∈[0,240]")
    ax2.fill_between(lams, 0, t_high, color="#DCFCE7", alpha=0.45)
    ax2.plot(lams, t_emp, color="#047857", lw=1.7, label="Cold OOS 1× (Δr=2.16)")
    ax2.plot(lams, t_high, color="#2563EB", lw=1.15, ls="--", label="Cold ideal (Δr=4.0)")
    ax2.plot(lams, t_prewarm, color="#7C3AED", lw=1.45, ls="-.", label="Pre-warmed fit (361 drops/pulse)")

    # Cold-start 600 s empirical points (allocated pod-s lambda*, T_inter in min)
    cold_pts = [
        (0.234, 200.0 / 60.0, "3× (3.3m)", (0.52, 2.3)),
        (0.343, 300.0 / 60.0, "2× (5.0m)", (0.52, 5.2)),
        (0.630, 600.0 / 60.0, "1× (10.0m)", (0.08, 9.2)),
    ]
    for lx, ty, lbl, (dx, dy) in cold_pts:
        ax2.scatter([lx], [ty], color="#BE123C", s=26, zorder=5, edgecolors="white", linewidths=0.5)
        ax2.annotate(
            lbl,
            xy=(lx, ty),
            xytext=(lx + dx, ty + dy),
            fontsize=6.5,
            color="#881337",
            fontweight="bold",
            arrowprops={"arrowstyle": "-", "color": "#FDA4AF", "lw": 0.7},
        )

    # Pre-warmed n=5 30m composite point (2 pulses across 30 min -> 15 min/pulse, lambda*_alloc = 4.10)
    comp_x, comp_y = 4.102, 900.0 / 60.0
    ax2.scatter([comp_x], [comp_y], marker="D", color="#7C3AED", s=30, zorder=6,
                edgecolors="white", linewidths=0.5)
    ax2.annotate(
        "30m comp. fit (n=5,\nλ*=4.10, T*=14.2m)",
        xy=(comp_x, comp_y),
        xytext=(2.32, 18.5),
        fontsize=6.2,
        color="#5B21B6",
        fontweight="bold",
        arrowprops={"arrowstyle": "->", "color": "#A78BFA", "lw": 0.8},
    )

    ax2.set_xlabel("SLA Penalty Ratio λ (pod-s per drop)")
    ax2.set_ylabel("Break-Even Inter-Arrival T* (min)")
    ax2.set_xlim(0, 4.45)
    ax2.set_ylim(0, 52)
    ax2.set_title("(b) Floor Break-Even Design Frontier", fontweight="bold", pad=5)
    ax2.grid(True, color="#E2E8F0", lw=0.6)
    ax2.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", framealpha=0.92, fontsize=6.1)

    pdf_out = OUT_DIR / "fig_r2_coldstart_breakeven.pdf"
    fig.savefig(pdf_out, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {pdf_out}")
    print("Uniform Tuned 70% mean:", np.mean(uni_data["calibrated_hpa"]))
    print("LogNormal Tuned 70% mean:", np.mean(log_data["calibrated_hpa"]))


if __name__ == "__main__":
    main()
