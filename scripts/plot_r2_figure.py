#!/usr/bin/env python3
"""Generate publication-grade 2-panel R2 figure:
  (a) Variable Cold-Start burst error distributions (Uniform [5,25]s vs LogNormal, n=5-10)
  (b) Break-Even Burst Inter-Arrival Curve T*(lambda) with empirical 1x/2x/3x & 30m points.
"""
from __future__ import annotations

import csv
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[1]
AN = REPO / "results" / "live_trace_phase" / "expansion_r2" / "analysis"
OUT_DIR = REPO / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark" / "figures"


def main() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.0,
        "axes.titlesize": 8.8,
        "axes.labelsize": 8.0,
        "xtick.labelsize": 7.4,
        "ytick.labelsize": 7.4,
        "legend.fontsize": 7.0,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })

    # Load all variable coldstart runs from tail_slo_all_runs.csv
    all_runs = list(csv.DictReader((AN / "tail_slo_all_runs.csv").open(encoding="utf-8")))
    uni_data = {a: [] for a in ("calibrated_hpa", "holtwinters_tuned", "hpa_tuned_min5", "linear_70")}
    log_data = {a: [] for a in ("calibrated_hpa", "holtwinters_tuned", "hpa_tuned_min5", "linear_70")}
    for r in all_runs:
        sub = (r.get("subcampaign") or r.get("path") or "").lower()
        arm = r.get("arm", "")
        if arm not in uni_data:
            continue
        if "uniform" in sub:
            uni_data[arm].append(float(r["error_pct"]))
        elif "lognormal" in sub:
            log_data[arm].append(float(r["error_pct"]))

    # Load breakeven summary
    bes = json.loads((AN / "r2_breakeven_summary.json").read_text(encoding="utf-8"))
    drops_emp = float(bes["drops_per_60s_pulse_emp"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.15, 2.55), gridspec_kw={"wspace": 0.28})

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
            bp = ax1.boxplot(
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

    ax1.axhline(1.0, color="#DC2626", ls="--", lw=0.9, alpha=0.8)
    ax1.text(3.35, 2.5, r"$\epsilon=1\%$", color="#DC2626", fontsize=6.8, ha="right", va="bottom")
    ax1.set_xticks(x_base)
    ax1.set_xticklabels(arm_labels)
    ax1.set_ylabel("Burst Error Rate (%)")
    ax1.set_ylim(-2.5, 69)
    ax1.set_title("(a) Variable Cold-Start Burst Errors", fontweight="bold", pad=5)
    ax1.grid(axis="y", color="#E2E8F0", lw=0.6)

    from matplotlib.patches import Patch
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

    # Panel (b): Break-Even Burst Inter-Arrival Curve T*(lambda)
    lams = np.linspace(0.1, 3.5, 200)
    t_stab = (60.0 + (lams * drops_emp) / 2.0) / 60.0   # stabilized delta_r = 2.0 pod-s/s
    t_ideal = (60.0 + (lams * drops_emp) / 4.0) / 60.0  # ideal valley delta_r = 4.0 pod-s/s

    ax2.fill_between(lams, 0, t_stab, color="#DCFCE7", alpha=0.55, label="Min-5 floor favored (stab.)")
    ax2.plot(lams, t_stab, color="#047857", lw=1.7, label=r"Stabilized ($\Delta r=2$ pod-s/s)")
    ax2.plot(lams, t_ideal, color="#2563EB", lw=1.4, ls="--", label=r"Ideal valley ($\Delta r=4$ pod-s/s)")

    # Plot empirical break-even points (lambda*, T_inter in min)
    emp_pts = [
        (0.249, 200.0 / 60.0, "3x (3.3m)", (0.48, 0.2)),
        (0.367, 300.0 / 60.0, "2x (5m)", (0.68, 2.5)),
        (0.647, 600.0 / 60.0, "1x (10m)", (0.38, 4.5)),
        (3.073, 1800.0 / 60.0, "30m comp.", (-0.78, -6.2)),
    ]
    for lx, ty, lbl, (dx, dy) in emp_pts:
        ax2.scatter([lx], [ty], color="#BE123C", s=26, zorder=5, edgecolors="white", linewidths=0.5)
        ax2.annotate(
            lbl,
            xy=(lx, ty),
            xytext=(lx + dx, ty + dy),
            fontsize=6.7,
            color="#881337",
            fontweight="bold",
            arrowprops={"arrowstyle": "-", "color": "#FDA4AF", "lw": 0.7},
        )

    ax2.set_xlabel(r"SLA Penalty Ratio $\lambda$ (pod-s per drop)")
    ax2.set_ylabel(r"Break-Even Inter-Arrival $T^*$ (min)")
    ax2.set_xlim(0, 3.5)
    ax2.set_ylim(0, 44)
    ax2.set_title("(b) Floor Break-Even Design Frontier", fontweight="bold", pad=5)
    ax2.grid(True, color="#E2E8F0", lw=0.6)
    ax2.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", framealpha=0.92)

    pdf_out = OUT_DIR / "fig_r2_coldstart_breakeven.pdf"
    png_out = OUT_DIR / "fig_r2_coldstart_breakeven.png"
    fig.savefig(pdf_out, bbox_inches="tight")
    fig.savefig(png_out, dpi=220, bbox_inches="tight")
    print(f"Saved {pdf_out} and {png_out}")
    print("Uniform counts:", {k: len(v) for k, v in uni_data.items()})
    print("LogNormal counts:", {k: len(v) for k, v in log_data.items()})


if __name__ == "__main__":
    main()
