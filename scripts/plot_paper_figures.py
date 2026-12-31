#!/usr/bin/env python3
"""Generate vector figures for the Overleaf article from committed R3/R4 result summaries."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# Single-column IEEE width ~3.5 in at 9 pt
COL_W = 3.45

plt.rcParams.update(
    {
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.family": "serif",
        "font.size": 8,
        "axes.labelsize": 8,
        "axes.titlesize": 8.5,
        "legend.fontsize": 6.3,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "figure.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.05,
    }
)

COLORS = {
    "soft": "#4C72B0",
    "tuned": "#55A868",
    "hw": "#C44E52",
    "min5": "#2B8CBE",
}


def _legend_below_axes(ax, ncol: int = 3, y: float = -0.16) -> None:
    """Compact legend just under the axes (axes coordinates)."""
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, y),
        ncol=ncol,
        frameon=False,
        fontsize=5.8,
        handlelength=0.9,
        handletextpad=0.35,
        columnspacing=0.65,
        borderaxespad=0.0,
    )


_MODEL_SHORT = {
    "persistence": "pers.",
    "gbdt": "GBDT",
    "moving_average_6": "MA-6",
    "hw_period_6": "HW-6",
    "hw_train_selected": "HW-sel.",
}


def fig_historical_capacity() -> None:
    patterns = ["Seasonal", "Burst"]
    arms = ["Soft HPA", "Holt\u2013Winters", "Tuned HPA"]
    means = np.array(
        [
            [943.01, 766.80, 583.25],
            [1088.25, 728.38, 653.40],
        ]
    )
    sds = np.array(
        [
            [94.07, 39.61, 79.59],
            [274.75, 46.49, 24.74],
        ]
    )
    x = np.arange(len(patterns))
    width = 0.22
    fig, ax = plt.subplots(figsize=(COL_W, 2.55))
    for i, (arm, color_key) in enumerate(zip(arms, ("soft", "hw", "tuned"))):
        ax.bar(
            x + (i - 1) * width,
            means[:, i],
            width,
            yerr=sds[:, i],
            capsize=2,
            label=arm,
            color=COLORS[color_key],
            edgecolor="black",
            linewidth=0.35,
        )
    ymax = float(np.max(means + sds))
    ax.set_ylim(0, ymax * 1.12)
    ax.set_ylabel("Ready pod-seconds\n(mean ± SD, n=3)")
    ax.set_xticks(x)
    ax.set_xticklabels(patterns)
    ax.set_title("Historical Protocol A (120 s, capacity only)")
    _legend_below_axes(ax, y=-0.20)
    fig.subplots_adjust(bottom=0.19, top=0.88)
    fig.savefig(OUT / "fig_historical_pods.pdf", pad_inches=0.02)
    plt.close(fig)


def fig_live_qos() -> None:
    """Overload-oriented unified 4-vCPU live replays (n=5 per cell)."""
    summary_fp = REPO / "results" / "live_trace_phase" / "expansion_r4" / "analysis" / "r4_multipattern_n5_summary.csv"
    rows = {(r["dataset"], r["arm"]): r for r in csv.DictReader(summary_fp.open(encoding="utf-8"))}

    workloads = [("nasa", "NASA"), ("onoff_d1_s81", "On/off"), ("stepped_d1_s62", "Stepped")]
    arm_specs = [
        ("strawman_hpa", "Soft 50%", COLORS["soft"]),
        ("calibrated_hpa", "Tuned 70%", COLORS["tuned"]),
        ("holtwinters", "Holt\u2013Winters", COLORS["hw"]),
        ("hpa_tuned_min5", "Min-5 HPA", "#8172B2"),
    ]
    x = np.arange(len(workloads))
    width = 0.185

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(COL_W, 3.72), sharex=True)
    for j, (ds_key, _) in enumerate(workloads):
        present = [(arm_key, label, col) for arm_key, label, col in arm_specs if (ds_key, arm_key) in rows]
        m_cnt = len(present)
        grp_offsets = [(k - (m_cnt - 1) / 2.0) * width for k in range(m_cnt)]
        for k, (arm_key, label, col) in enumerate(present):
            r = rows[(ds_key, arm_key)]
            err_m = float(r["error_pct_mean"])
            err_s = float(r["error_pct_sd"])
            pod_m = float(r["allocated_pod_s_mean"])
            pod_s = float(r["allocated_pod_s_sd"])
            ax1.bar(
                x[j] + grp_offsets[k],
                err_m,
                width,
                yerr=err_s,
                capsize=1.8,
                error_kw={"lw": 0.55},
                label=label,
                color=col,
                edgecolor="black",
                linewidth=0.35,
            )
            ax2.bar(
                x[j] + grp_offsets[k],
                pod_m,
                width,
                yerr=pod_s,
                capsize=1.8,
                error_kw={"lw": 0.55},
                label=label,
                color=col,
                edgecolor="black",
                linewidth=0.35,
            )

    ax1.axhline(1.0, color="#DC2626", ls="--", lw=0.8, alpha=0.85)
    ax1.text(2.38, 3.0, "1% SLO", color="#DC2626", fontsize=6.0, ha="right")
    ax1.set_ylabel("Error rate (%)\n(mean ± SD, n=5)")
    ax1.set_title("Overload-oriented replays (unified 4-vCPU, n=5)", pad=5)
    ax1.set_ylim(0, 74)
    ax1.set_xticks(x)
    ax1.set_xticklabels([w[1] for w in workloads])

    ax2.set_yscale("log")
    ax2.set_ylabel("Allocated pod-s\n(log scale, n=5)")
    ax2.set_ylim(900, 22000)
    ax2.set_xticks(x)
    ax2.set_xticklabels([w[1] for w in workloads])

    handles, leg_labels = ax1.get_legend_handles_labels()
    seen: set[str] = set()
    h_unique, l_unique = [], []
    for h, lab in zip(handles, leg_labels):
        if lab in seen:
            continue
        seen.add(lab)
        h_unique.append(h)
        l_unique.append(lab)
    ax2.legend(
        h_unique,
        l_unique,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.26),
        ncol=4,
        frameon=False,
        fontsize=5.6,
        handlelength=0.85,
        handletextpad=0.3,
        columnspacing=0.55,
        borderaxespad=0.0,
    )
    fig.subplots_adjust(bottom=0.17, top=0.93, hspace=0.28)
    fig.savefig(OUT / "fig_live_qos.pdf", pad_inches=0.02)
    plt.close(fig)


def fig_offline_mae() -> None:
    summary = REPO / "results" / "dataset_phase" / "offline_summary.csv"
    if not summary.exists():
        return
    by_pattern: dict[str, tuple[str, float]] = {}
    with summary.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("horizon_steps") != "1":
                continue
            pattern = row["pattern"]
            mae = float(row["mae"])
            model = row["model"]
            if pattern not in by_pattern or mae < by_pattern[pattern][1]:
                by_pattern[pattern] = (model, mae)
    patterns = sorted(by_pattern.keys())
    maes = [by_pattern[p][1] for p in patterns]
    models = [by_pattern[p][0] for p in patterns]
    short_models = [_MODEL_SHORT.get(m, m) for m in models]

    fig, ax = plt.subplots(figsize=(COL_W, 3.05))
    y = np.arange(len(patterns))
    ax.barh(y, maes, color="#8172B2", edgecolor="black", linewidth=0.35, height=0.55)
    ax.set_yticks(y)
    ax.set_yticklabels(patterns, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("Mean MAE (15 min horizon)")
    ax.set_title("D1 offline: best model per pattern")
    xmax = max(maes) * 1.36
    ax.set_xlim(0, xmax)
    for yi, val, sm in zip(y, maes, short_models):
        ax.text(
            val + xmax * 0.02,
            yi,
            f"{val:.2f} ({sm})",
            va="center",
            ha="left",
            fontsize=6,
        )
    fig.subplots_adjust(left=0.20, right=0.98)
    fig.savefig(OUT / "fig_offline_mae.pdf")
    plt.close(fig)


def fig_nasa_rei() -> None:
    """NASA n=5 unified 4-vCPU trade-off: why unmasked REI misleads vs SLO-gated REI_1%."""
    summary_fp = REPO / "results" / "live_trace_phase" / "expansion_r4" / "analysis" / "r4_multipattern_n5_summary.csv"
    rows = {r["arm"]: r for r in csv.DictReader(summary_fp.open(encoding="utf-8")) if r["dataset"] == "nasa"}

    arms = ["strawman_hpa", "calibrated_hpa", "holtwinters", "hpa_tuned_min5"]
    labels = ["Soft 50%", "Tuned 70%", "Holt\u2013Winters", "Min-5 HPA"]
    colors = [COLORS["soft"], COLORS["tuned"], COLORS["hw"], "#8172B2"]

    err = [float(rows[a]["error_pct_mean"]) for a in arms]
    err_sd = [float(rows[a]["error_pct_sd"]) for a in arms]
    raw_rei = [float(rows[a]["rei_alloc_mean"]) for a in arms]
    gated_rei = [0.0 if err[i] > 1.0 else float(rows[arms[i]]["rei_1pct_alloc_mean"]) for i in range(len(arms))]
    cost = [float(rows[a]["cost_per_succ_alloc_mean"]) for a in arms]

    x = np.arange(len(labels))
    w = 0.30

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(COL_W * 1.66, 2.62))
    ax1.bar(x, err, width=0.45, yerr=err_sd, capsize=2, error_kw={"lw": 0.6},
            color=colors, edgecolor="black", linewidth=0.35)
    ax1.axhline(1.0, color="#DC2626", ls="--", lw=0.85)
    ax1.text(3.22, 3.0, "1% SLO", color="#DC2626", fontsize=6.0, ha="right")
    ax1.set_ylabel("Request error rate (%)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, rotation=16, ha="right")
    ax1.set_title("Errors (unified 4-vCPU, n=5)", pad=4)
    ax1.set_ylim(0, 70)

    ax2.bar(x - w / 2, raw_rei, w, facecolor="none", edgecolor="#64748B", hatch="///",
            linewidth=0.5, label="Unmasked REI")
    ax2.bar(x + w / 2, gated_rei, w, color=colors, edgecolor="black",
            linewidth=0.35, label="SLO-gated REI (≤1%)")
    for idx_i in range(3):
        ax2.text(x[idx_i] + w / 2, 0.008, "infeas.", rotation=90, ha="center", va="bottom",
                 fontsize=5.5, color="#B91C1C", fontweight="bold")
    ax2b = ax2.twinx()
    ax2b.plot(x, cost, "o--", color="#1E293B", markersize=3.8, linewidth=0.9, label="Alloc. pod-s/succ")
    ax2.set_ylabel("Efficiency index (alloc.)")
    ax2b.set_ylabel("Alloc. pod-s / success")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, rotation=16, ha="right")
    ax2.set_title("SLO-gated vs unmasked REI", pad=4)
    ax2.set_ylim(0, 0.265)
    ax2b.set_ylim(0, 0.24)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=5.4, frameon=False)
    fig.suptitle("NASA overload (n=5): SLO-gated efficiency eliminates overload bias", fontsize=8.3, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(OUT / "fig_nasa_rei.pdf", pad_inches=0.03)
    plt.close(fig)


def main() -> None:
    fig_historical_capacity()
    fig_live_qos()
    fig_offline_mae()
    fig_nasa_rei()
    print(f"Wrote figures to {OUT}")


if __name__ == "__main__":
    main()
