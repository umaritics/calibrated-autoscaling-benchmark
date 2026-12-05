#!/usr/bin/env python3
"""Generate publication-grade live time-series trajectory figure from archived NASA & On/Off raw logs."""
from __future__ import annotations

import csv
import json
import pathlib
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "results" / "followup"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_run_series(run_dir: pathlib.Path, warmup_s: float = 120.0, duration_s: float = 420.0):
    # Load trace.csv (offered RPS per 10s bin)
    trace_t, trace_rps = [], []
    with (run_dir / "trace.csv").open(encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f)):
            t = float(row.get("replay_second", i * 10))
            if t < duration_s:
                trace_t.append(t)
                trace_rps.append(float(row["target_rps"]))

    # Load metrics.jsonl (ready & desired replicas)
    m_t, m_ready, m_desired = [], [], []
    with (run_dir / "metrics.jsonl").open(encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            el = float(rec["elapsed_seconds"]) - warmup_s
            if el < -5 or el > duration_s + 5:
                continue
            objs = rec.get("objects", {})
            items = objs.get("items", []) if isinstance(objs, dict) else []
            ready = None
            desired = None
            for it in items:
                if it.get("kind") == "Deployment":
                    st = it.get("status", {})
                    sp = it.get("spec", {})
                    ready = int(st.get("readyReplicas") or 0)
                    desired = int(sp.get("replicas") or 0)
                    break
            if ready is not None:
                m_t.append(max(0.0, min(duration_s, el)))
                m_ready.append(ready)
                m_desired.append(desired)

    # Load requests.csv -> bin error rate per 10s
    bin_tot = defaultdict(int)
    bin_err = defaultdict(int)
    with (run_dir / "requests.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("phase") != "measurement":
                continue
            t = float(row["planned_s"]) - warmup_s
            if 0 <= t < duration_s:
                b = int(t // 10) * 10
                bin_tot[b] += 1
                if row.get("status") != "200" or row.get("error"):
                    bin_err[b] += 1
    e_t = sorted(bin_tot.keys())
    e_pct = [100.0 * bin_err[b] / bin_tot[b] for b in e_t]
    return (np.array(trace_t), np.array(trace_rps)), (np.array(m_t), np.array(m_ready), np.array(m_desired)), (np.array(e_t) + 5.0, np.array(e_pct))


def main() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.5,
        "axes.titlesize": 9.5,
        "axes.labelsize": 8.5,
        "legend.fontsize": 7.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })

    scenarios = [
        ("NASA July 1995 Overload (420 s)", ROOT / "results/live_trace_phase/first_comparison/nasa/repeat1"),
        ("On/Off Spike Workload (420 s)", ROOT / "results/live_trace_phase/onoff_first_comparison/onoff_d1_s81/repeat1"),
    ]
    arms = [
        ("strawman_hpa", "Soft HPA (50%) [2]", "#2563EB", "-"),
        ("calibrated_hpa", "Tuned HPA (70%)", "#059669", "-"),
        ("holtwinters", "Holt-Winters [2]", "#DC2626", "-"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(7.2, 4.1), sharex="col", gridspec_kw={"height_ratios": [1.35, 1.0], "hspace": 0.14, "wspace": 0.28})

    for col, (title, base_dir) in enumerate(scenarios):
        ax_top = axes[0, col]
        ax_bot = axes[1, col]
        ax_rps = ax_top.twinx()
        ax_rps.spines["top"].set_visible(False)

        rps_plotted = False
        for arm_key, label, color, ls in arms:
            (tt, trps), (mt, mready, mdes), (et, epct) = load_run_series(base_dir / arm_key)
            if not rps_plotted:
                ax_rps.fill_between(tt, 0, trps, step="post", color="#CBD5E1", alpha=0.38, label="Offered RPS")
                ax_rps.step(tt, trps, where="post", color="#64748B", lw=0.8, alpha=0.7)
                ax_rps.set_ylim(0, max(trps) * 1.22)
                if col == 1:
                    ax_rps.set_ylabel("Offered RPS", color="#475569")
                ax_rps.tick_params(axis="y", colors="#475569", labelsize=7.5)
                rps_plotted = True

            ax_top.step(mt, mready, where="post", color=color, lw=1.6, ls=ls, label=label)
            ax_top.step(mt, mdes, where="post", color=color, lw=0.8, ls=":", alpha=0.55)
            ax_bot.plot(et, epct, color=color, lw=1.45, label=label)

        ax_top.set_title(title, fontweight="bold", pad=6)
        if col == 0:
            ax_top.set_ylabel("Ready Replicas (solid)\nDesired (dotted)")
            ax_bot.set_ylabel("10 s Error Rate (%)")
        ax_top.set_ylim(0, 14 if col == 0 else 16)
        ax_bot.set_ylim(-2, 102)
        ax_bot.set_xlabel("Measurement Time (s)")
        ax_top.grid(axis="y", color="#E2E8F0", lw=0.6)
        ax_bot.grid(axis="y", color="#E2E8F0", lw=0.6)
        ax_top.set_zorder(ax_rps.get_zorder() + 1)
        ax_top.patch.set_visible(False)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    # Add dummy handle for offered RPS
    from matplotlib.patches import Patch
    handles.append(Patch(facecolor="#CBD5E1", edgecolor="#64748B", alpha=0.55, label="Offered RPS (right axis)"))
    labels.append("Offered RPS (right axis)")
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=4, frameon=False)
    fig.subplots_adjust(top=0.86, bottom=0.12, left=0.10, right=0.92)

    pdf_out = OUT_DIR / "fig_live_timeseries.pdf"
    png_out = OUT_DIR / "fig_live_timeseries.png"
    fig.savefig(pdf_out, bbox_inches="tight")
    fig.savefig(png_out, dpi=220, bbox_inches="tight")
    print(f"Saved {pdf_out} and {png_out}")


if __name__ == "__main__":
    main()
