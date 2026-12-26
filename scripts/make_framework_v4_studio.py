#!/usr/bin/env python3
"""Studio-Grade Publication Architecture Diagram (Editable PPTX).

Fixes all PowerPoint connector/shape shadow artifacts, renders crisp 600-DPI anti-aliased
vector icons & smooth integrated analytical plots via Matplotlib Bezier/Agg paths, and
pairs editable native PowerPoint cards/typography with tasteful soft highlighting colors.

Aspect ratio matches fig_framework_alt2 (12.4 x 7.38 in -> 1.680:1) so IEEEtran two-column
pagination will not shift when exported to PDF.
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.path import Path as MPath
import numpy as np

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

REPO = Path(__file__).resolve().parents[1]
OUT_DIR = REPO / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark" / "figures" / "alternates"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "fig_framework_v4_studio.pptx"

ASSET_DIR = Path(r"C:\Users\HP\.gemini\antigravity\brain\bd7eaeea-5bad-434f-b463-f225ffbca432\scratch\v4_assets")
ASSET_DIR.mkdir(parents=True, exist_ok=True)

# Exact 1.680 aspect ratio matching alt2 (11.6 / 6.9 = 1.681)
W, H = 12.4, 7.38
FONT = "Segoe UI"


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h.lstrip("#"))


# ---------------------------------------------------------------------
# TASTEFUL EDITORIAL HIGHLIGHT PALETTE (Soft Tints, Zero Shocking Neon)
# ---------------------------------------------------------------------
NAVY_DARK = "#0F172A"
NAVY = "#162B4D"
NAVY_MID = "#1E3A5F"

INDIGO = "#3B5BDB"
INDIGO_SOFT = "#EEF2FF"
INDIGO_PLANE = "#F5F7FF"
INDIGO_BD = "#C7D7FE"

TEAL = "#0F766E"
TEAL_BRIGHT = "#0D9488"
TEAL_SOFT = "#E6FFFA"
TEAL_PLANE = "#F2FAF8"
TEAL_BD = "#99E6D8"

SAGE = "#15803D"
SAGE_SOFT = "#ECFDF5"
SAGE_PLANE = "#F3FAF6"
SAGE_BD = "#B7E4C7"

AMBER = "#B45309"
AMBER_LINE = "#D97706"
AMBER_SOFT = "#FFFBEB"
AMBER_BD = "#FDE68A"

ROSE = "#BE123C"
ROSE_SOFT = "#FFF1F2"
ROSE_BD = "#FECDD3"

SURFACE = "#F8FAFC"
BORDER = "#CBD5E1"
BORDER_LIGHT = "#E2E8F0"
INK = "#0F172A"
SLATE = "#334155"
MUTED = "#475569"
SUBTLE = "#64748B"


# =====================================================================
# PART 1: STUDIO-GRADE ANTI-ALIASED VECTOR ICONS & MINI-PLOTS (600 DPI)
# =====================================================================
def _new_icon_fig(size_in=0.6, dpi=600):
    fig, ax = plt.subplots(figsize=(size_in, size_in), dpi=dpi)
    fig.patch.set_alpha(0.0)
    ax.set_facecolor((0, 0, 0, 0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def _save_fig(fig, name: str) -> str:
    p = ASSET_DIR / name
    fig.savefig(p, transparent=True, bbox_inches="tight", pad_inches=0.01)
    plt.close(fig)
    return str(p)


def build_icons() -> dict[str, str]:
    paths: dict[str, str] = {}

    # 1. Official-geometry Kubernetes 7-spoke Helm badge
    for tag_name, bg_col, fg_col in [("k8s_header", "#3B82F6", "#FFFFFF"), ("k8s_indigo", INDIGO, "#FFFFFF")]:
        fig, ax = _new_icon_fig(0.7, 600)
        angles = [math.pi / 2 + 2 * math.pi * k / 7 for k in range(7)]
        verts = [(50 + 46 * math.cos(a), 50 + 46 * math.sin(a)) for a in angles]
        poly = mpatches.Polygon(verts, closed=True, facecolor=bg_col, edgecolor="none", joinstyle="round")
        ax.add_patch(poly)
        # Outer & inner wheel rings
        ax.add_patch(mpatches.Circle((50, 50), 23, fill=False, edgecolor=fg_col, lw=3.2))
        ax.add_patch(mpatches.Circle((50, 50), 7.5, fill=False, edgecolor=fg_col, lw=2.6))
        for a in angles:
            x1, y1 = 50 + 7.5 * math.cos(a), 50 + 7.5 * math.sin(a)
            x2, y2 = 50 + 31.5 * math.cos(a), 50 + 31.5 * math.sin(a)
            ax.plot([x1, x2], [y1, y2], color=fg_col, lw=2.8, solid_capstyle="round")
            hx, hy = 50 + 32.5 * math.cos(a), 50 + 32.5 * math.sin(a)
            ax.add_patch(mpatches.Circle((hx, hy), 2.3, facecolor=fg_col, edgecolor="none"))
        paths[tag_name] = _save_fig(fig, f"{tag_name}.png")

    # 2. Control Sliders icon (Layer I header)
    fig, ax = _new_icon_fig(0.55, 600)
    ax.add_patch(mpatches.FancyBboxPatch((8, 8), 84, 84, boxstyle="round,pad=0,rounding_size=18",
                                         facecolor=INDIGO_SOFT, edgecolor=INDIGO, lw=3.5))
    for y_pos, kx in [(70, 38), (50, 66), (30, 44)]:
        ax.plot([22, 78], [y_pos, y_pos], color="#94A3B8", lw=3.2, solid_capstyle="round")
        ax.plot([22, kx], [y_pos, y_pos], color=INDIGO, lw=3.6, solid_capstyle="round")
        ax.add_patch(mpatches.Circle((kx, y_pos), 6.8, facecolor="#FFFFFF", edgecolor=INDIGO, lw=3.2, zorder=4))
    paths["sliders"] = _save_fig(fig, "icon_sliders.png")

    # 3. Target Gauge icon (Reactive HPA)
    fig, ax = _new_icon_fig(0.55, 600)
    ax.add_patch(mpatches.FancyBboxPatch((6, 6), 88, 88, boxstyle="round,pad=0,rounding_size=20",
                                         facecolor=INDIGO_SOFT, edgecolor="none"))
    arc_bg = mpatches.Arc((50, 38), 58, 58, angle=0, theta1=0, theta2=180, edgecolor="#CBD5E1", lw=5.0, capstyle="round")
    arc_fg = mpatches.Arc((50, 38), 58, 58, angle=0, theta1=52, theta2=180, edgecolor=INDIGO, lw=5.0, capstyle="round")
    ax.add_patch(arc_bg)
    ax.add_patch(arc_fg)
    ax.plot([50, 69], [38, 61], color=ROSE, lw=3.8, solid_capstyle="round")
    ax.add_patch(mpatches.Circle((50, 38), 5.5, facecolor=INDIGO, edgecolor="#FFFFFF", lw=1.5, zorder=5))
    paths["gauge_indigo"] = _save_fig(fig, "icon_gauge_indigo.png")

    # 4. Trend Forecast icon (Predictive PHPA)
    fig, ax = _new_icon_fig(0.55, 600)
    ax.add_patch(mpatches.FancyBboxPatch((6, 6), 88, 88, boxstyle="round,pad=0,rounding_size=20",
                                         facecolor=TEAL_SOFT, edgecolor="none"))
    ax.plot([18, 38, 54, 78], [30, 52, 42, 70], color=TEAL, lw=4.5, solid_capstyle="round", solid_joinstyle="round")
    ax.plot([63, 78, 78], [70, 70, 55], color=TEAL, lw=4.5, solid_capstyle="round", solid_joinstyle="round")
    paths["trend"] = _save_fig(fig, "icon_trend.png")

    # 5. Lock icon (Static Oracle)
    fig, ax = _new_icon_fig(0.55, 600)
    ax.add_patch(mpatches.FancyBboxPatch((6, 6), 88, 88, boxstyle="round,pad=0,rounding_size=20",
                                         facecolor="#F1F5F9", edgecolor="none"))
    shackle = mpatches.Arc((50, 54), 32, 34, angle=0, theta1=0, theta2=180, edgecolor=SLATE, lw=4.5)
    ax.add_patch(shackle)
    ax.plot([34, 34], [46, 54], color=SLATE, lw=4.5)
    ax.plot([66, 66], [46, 54], color=SLATE, lw=4.5)
    ax.add_patch(mpatches.FancyBboxPatch((26, 20), 48, 32, boxstyle="round,pad=0,rounding_size=7",
                                         facecolor=SLATE, edgecolor="none"))
    ax.add_patch(mpatches.Circle((50, 36), 4.5, facecolor="#FFFFFF"))
    paths["lock"] = _save_fig(fig, "icon_lock.png")

    # 6. Cluster Node icon (Layer II header)
    fig, ax = _new_icon_fig(0.55, 600)
    ax.add_patch(mpatches.FancyBboxPatch((8, 8), 84, 84, boxstyle="round,pad=0,rounding_size=18",
                                         facecolor=TEAL_SOFT, edgecolor=TEAL, lw=3.5))
    for y0 in [56, 24]:
        ax.add_patch(mpatches.FancyBboxPatch((20, y0), 60, 20, boxstyle="round,pad=0,rounding_size=5",
                                             facecolor="#FFFFFF", edgecolor=TEAL, lw=2.6))
        ax.add_patch(mpatches.Circle((30, y0 + 10), 3.5, facecolor=TEAL))
        ax.plot([42, 70], [y0 + 10, y0 + 10], color="#94A3B8", lw=2.6, solid_capstyle="round")
    paths["server"] = _save_fig(fig, "icon_server.png")

    # 7. Async HTTP Traffic Dispatch icon (Open-Loop Client)
    fig, ax = _new_icon_fig(0.55, 600)
    ax.add_patch(mpatches.FancyBboxPatch((6, 6), 88, 88, boxstyle="round,pad=0,rounding_size=20",
                                         facecolor=INDIGO_SOFT, edgecolor="none"))
    for y_pos, x_end, col in [(68, 76, INDIGO), (50, 82, TEAL_BRIGHT), (32, 70, INDIGO)]:
        ax.plot([20, x_end], [y_pos, y_pos], color=col, lw=4.0, solid_capstyle="round")
        ax.plot([x_end - 10, x_end, x_end - 10], [y_pos + 8, y_pos, y_pos - 8],
                color=col, lw=4.0, solid_capstyle="round", solid_joinstyle="round")
    paths["traffic"] = _save_fig(fig, "icon_traffic.png")

    # 8. Isometric OCI Container / Pod Cube icon (inside Ready Pods)
    fig, ax = _new_icon_fig(0.55, 600)
    cx, cy, r = 50, 50, 38
    top = [(cx, cy + r), (cx + r * 0.866, cy + r * 0.5), (cx, cy), (cx - r * 0.866, cy + r * 0.5)]
    left = [(cx - r * 0.866, cy + r * 0.5), (cx, cy), (cx, cy - r), (cx - r * 0.866, cy - r * 0.5)]
    right = [(cx, cy), (cx + r * 0.866, cy + r * 0.5), (cx + r * 0.866, cy - r * 0.5), (cx, cy - r)]
    ax.add_patch(mpatches.Polygon(top, closed=True, facecolor="#99F6E4", edgecolor=TEAL, lw=2.8, joinstyle="round"))
    ax.add_patch(mpatches.Polygon(left, closed=True, facecolor="#5EEAD4", edgecolor=TEAL, lw=2.8, joinstyle="round"))
    ax.add_patch(mpatches.Polygon(right, closed=True, facecolor="#14B8A6", edgecolor=TEAL, lw=2.8, joinstyle="round"))
    paths["pod_cube"] = _save_fig(fig, "icon_pod_cube.png")

    # 9. Crisp Stopwatch icon (Cold-Start Pod & lag badge)
    fig, ax = _new_icon_fig(0.55, 600)
    ax.add_patch(mpatches.Circle((50, 46), 33, facecolor="#FEF3C7", edgecolor=AMBER_LINE, lw=4.2))
    ax.plot([42, 58], [86, 86], color=AMBER_LINE, lw=4.5, solid_capstyle="round")
    ax.plot([50, 50], [79, 86], color=AMBER_LINE, lw=4.5, solid_capstyle="round")
    ax.plot([50, 50], [46, 65], color=AMBER, lw=4.0, solid_capstyle="round")
    ax.plot([50, 64], [46, 38], color=AMBER, lw=4.0, solid_capstyle="round")
    ax.add_patch(mpatches.Circle((50, 46), 3.8, facecolor=AMBER))
    paths["clock"] = _save_fig(fig, "icon_clock.png")

    # 10. Crisp Pulse / Metrics Scraper icon
    fig, ax = _new_icon_fig(0.55, 600)
    ax.add_patch(mpatches.FancyBboxPatch((6, 6), 88, 88, boxstyle="round,pad=0,rounding_size=20",
                                         facecolor=TEAL_SOFT, edgecolor="none"))
    ax.plot([16, 32, 42, 56, 66, 84], [50, 50, 74, 26, 56, 56],
            color=TEAL, lw=4.2, solid_capstyle="round", solid_joinstyle="round")
    paths["pulse"] = _save_fig(fig, "icon_pulse.png")

    # 11. Crisp Shadow-Free Microprocessor Chip icon (4-vCPU Host)
    fig, ax = _new_icon_fig(0.55, 600)
    for p_pos in [32, 50, 68]:
        ax.plot([10, 22], [p_pos, p_pos], color=SLATE, lw=3.8, solid_capstyle="round")
        ax.plot([78, 90], [p_pos, p_pos], color=SLATE, lw=3.8, solid_capstyle="round")
        ax.plot([p_pos, p_pos], [10, 22], color=SLATE, lw=3.8, solid_capstyle="round")
        ax.plot([p_pos, p_pos], [78, 90], color=SLATE, lw=3.8, solid_capstyle="round")
    ax.add_patch(mpatches.FancyBboxPatch((22, 22), 56, 56, boxstyle="round,pad=0,rounding_size=10",
                                         facecolor="#F1F5F9", edgecolor=SLATE, lw=3.8))
    ax.add_patch(mpatches.FancyBboxPatch((34, 34), 32, 32, boxstyle="round,pad=0,rounding_size=5",
                                         facecolor="#FFFFFF", edgecolor=INDIGO, lw=2.8))
    for bx, bh in [(41, 12), (50, 20), (59, 15)]:
        ax.plot([bx, bx], [40, 40 + bh], color=INDIGO, lw=3.6, solid_capstyle="round")
    paths["chip"] = _save_fig(fig, "icon_chip.png")

    # 12. Smooth Bezier Heraldic Shield + Checkmark (Layer III & Gate)
    fig, ax = _new_icon_fig(0.55, 600)
    verts = [(50, 90), (84, 78), (84, 46), (84, 24), (50, 10), (16, 24), (16, 46), (16, 78), (50, 90)]
    codes = [MPath.MOVETO, MPath.LINETO, MPath.LINETO, MPath.CURVE3, MPath.CURVE3,
             MPath.CURVE3, MPath.CURVE3, MPath.LINETO, MPath.CLOSEPOLY]
    ax.add_patch(mpatches.PathPatch(MPath(verts, codes), facecolor=SAGE_SOFT, edgecolor=SAGE, lw=4.0, joinstyle="round"))
    ax.plot([34, 46, 67], [48, 36, 62], color=SAGE, lw=4.8, solid_capstyle="round", solid_joinstyle="round")
    paths["shield"] = _save_fig(fig, "icon_shield.png")

    # 13. True 3-Tier Cylinder Database icon (Empirical Evidence Corpus header)
    fig, ax = _new_icon_fig(0.55, 600)
    body_col = "#1E3A5F"
    stroke_col = "#93C5FD"
    # Cylinder body fill
    ax.add_patch(mpatches.Rectangle((20, 22), 60, 56, facecolor=body_col, edgecolor="none"))
    ax.add_patch(mpatches.Ellipse((50, 22), 60, 20, facecolor=body_col, edgecolor="none"))
    # Top full ellipse
    ax.add_patch(mpatches.Ellipse((50, 78), 60, 20, facecolor="#2563EB", edgecolor=stroke_col, lw=3.4))
    # Side vertical walls
    ax.plot([20, 20], [22, 78], color=stroke_col, lw=3.4, solid_capstyle="round")
    ax.plot([80, 80], [22, 78], color=stroke_col, lw=3.4, solid_capstyle="round")
    # Middle & bottom curved seams
    for sy in [59, 40, 22]:
        ax.add_patch(mpatches.Arc((50, sy), 60, 20, angle=0, theta1=180, theta2=360, edgecolor=stroke_col, lw=3.4))
    paths["database"] = _save_fig(fig, "icon_database.png")

    return paths


def build_mini_plots() -> dict[str, str]:
    plots: dict[str, str] = {}

    def _strip_fig(w_in, h_in):
        fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=600)
        fig.patch.set_alpha(0.0)
        ax.set_facecolor("#F8FAFC")
        for sp in ax.spines.values():
            sp.set_edgecolor("#E2E8F0")
            sp.set_linewidth(0.9)
        ax.set_xticks([])
        ax.set_yticks([])
        return fig, ax

    # 1. Reactive HPA: Smooth Utilization Crossing 70% Target + +-10% Deadband
    fig, ax = _strip_fig(2.70, 0.48)
    x = np.linspace(0, 10, 250)
    y = 26 + 56 / (1 + np.exp(-1.05 * (x - 5.4)))
    ax.axhspan(56, 74, color="#DBEAFE", alpha=0.75, lw=0)
    ax.axhline(65, color=INDIGO, ls="--", lw=1.25)
    ax.plot(x, y, color=INDIGO, lw=2.0)
    trig_idx = int(np.argmin(np.abs(y - 74)))
    ax.scatter([x[trig_idx]], [y[trig_idx]], color=ROSE, s=22, zorder=5)
    ax.text(0.28, 80, "70% target (±10% band)", fontsize=7.1, fontweight="bold", color=INDIGO, family="sans-serif")
    ax.text(7.55, 33, "Scale out", fontsize=6.9, fontweight="bold", color=ROSE, ha="center", family="sans-serif")
    ax.set_xlim(0, 10)
    ax.set_ylim(18, 100)
    plots["strip_reactive"] = _save_fig(fig, "strip_reactive.png")

    # 2. Predictive PHPA: Rolling History -> Shaded Forecast Horizon Cone
    fig, ax = _strip_fig(2.76, 0.48)
    t_split = 5.15
    t_max = 10.8
    t_hist = np.linspace(0.25, t_split, 160)
    y_hist = 44 + 19 * np.sin(t_hist * 1.35) + 1.6 * t_hist
    t_pts = np.linspace(0.65, t_split, 6)
    y_pts = 44 + 19 * np.sin(t_pts * 1.35) + 1.6 * t_pts
    t_pred = np.linspace(t_split, 10.25, 110)
    y_pred = 44 + 19 * np.sin(t_pred * 1.35) + 1.6 * t_pred
    ax.axvspan(t_split, t_max, color="#CCFBF1", alpha=0.60, lw=0)
    ax.fill_between(t_pred, y_pred - 10, y_pred + 10, color="#5EEAD4", alpha=0.30, lw=0)
    ax.axvline(t_split, color="#94A3B8", ls=":", lw=1.15)
    ax.plot(t_hist, y_hist, color=NAVY_MID, lw=1.8)
    ax.scatter(t_pts, y_pts, color=NAVY_MID, s=14, zorder=4)
    ax.plot(t_pred, y_pred, color=TEAL, ls="--", lw=2.0)
    ax.text(t_split / 2, 85, "Rolling history", fontsize=7.0, color=SLATE, fontweight="bold", ha="center")
    ax.text((t_split + t_max) / 2, 85, "Look-ahead forecast", fontsize=7.0, color=TEAL, fontweight="bold", ha="center")
    ax.set_xlim(0, t_max)
    ax.set_ylim(14, 108)
    plots["strip_predictive"] = _save_fig(fig, "strip_predictive.png")

    # 3. Static Oracle: Pinned 6 Seasonal / 8 Burst Replica Blocks
    fig, ax = _strip_fig(2.14, 0.48)
    for i in range(6):
        ax.add_patch(mpatches.FancyBboxPatch((0.35 + i * 1.15, 0.24), 0.95, 0.36,
                                             boxstyle="round,pad=0,rounding_size=0.08",
                                             facecolor=SLATE, edgecolor="none"))
    for i in range(6, 8):
        ax.add_patch(mpatches.FancyBboxPatch((0.35 + i * 1.15, 0.24), 0.95, 0.36,
                                             boxstyle="round,pad=0,rounding_size=0.08",
                                             facecolor="#DBEAFE", edgecolor=INDIGO, lw=1.0, ls="--"))
    ax.text(3.6, 0.72, "6 Fixed (Seasonal)", fontsize=7.0, fontweight="bold", color=SLATE, ha="center")
    ax.text(8.3, 0.72, "8 (Burst)", fontsize=7.0, fontweight="bold", color=INDIGO, ha="center")
    ax.set_xlim(0, 9.8)
    ax.set_ylim(0.08, 0.95)
    plots["strip_oracle"] = _save_fig(fig, "strip_oracle.png")

    # 4. 3-Panel Workload Archetype Strip (Seasonal | Burst | Stepped)
    fig, axes = plt.subplots(1, 3, figsize=(2.20, 0.56), dpi=600)
    fig.patch.set_alpha(0.0)
    plt.subplots_adjust(wspace=0.16)
    t = np.linspace(0, 1, 200)
    specs = [
        ("Seasonal", INDIGO, "#E0E7FF", 0.50 + 0.36 * np.sin(2 * np.pi * 1.5 * t)),
        ("Burst", ROSE, "#FFE4E6", np.where((t > 0.38) & (t < 0.62), 0.88, 0.18)),
        ("Stepped", TEAL, "#CCFBF1", np.where(t < 0.34, 0.20, np.where(t < 0.67, 0.54, 0.86))),
    ]
    for ax, (lbl, col, fill_c, yv) in zip(axes, specs):
        ax.set_facecolor("#F8FAFC")
        for sp in ax.spines.values():
            sp.set_edgecolor("#E2E8F0")
            sp.set_linewidth(0.8)
        ax.fill_between(t, 0.05, yv, color=fill_c, alpha=0.75)
        ax.plot(t, yv, color=col, lw=1.5)
        ax.set_xlim(0, 1)
        ax.set_ylim(0.02, 1.02)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel(lbl, fontsize=6.9, fontweight="bold", color=SLATE, labelpad=2.0)
    plots["strip_workloads"] = _save_fig(fig, "strip_workloads.png")

    # 5. Smooth Tail-Latency Density Plot (p99 / SLO Cutoff — zero overlap!)
    fig, ax = _strip_fig(2.54, 0.44)
    x = np.linspace(0.05, 6.0, 300)
    pdf = (1.0 / (x * 0.62 * np.sqrt(2 * np.pi))) * np.exp(-((np.log(x) - 0.05) ** 2) / (2 * 0.62 ** 2))
    ax.fill_between(x[x <= 3.15], 0, pdf[x <= 3.15], color="#DBEAFE", alpha=0.7)
    ax.fill_between(x[x >= 3.15], 0, pdf[x >= 3.15], color="#FECDD3", alpha=0.9)
    ax.plot(x, pdf, color=INDIGO, lw=1.7)
    ax.axvline(3.15, color=ROSE, ls="--", lw=1.25)
    ax.text(1.30, max(pdf) * 0.66, "HTTP-200", fontsize=7.0, fontweight="bold", color=INDIGO)
    ax.text(3.32, max(pdf) * 0.66, "SLO / p99 tail", fontsize=7.0, fontweight="bold", color=ROSE)
    ax.set_xlim(0, 6.0)
    ax.set_ylim(0, max(pdf) * 1.22)
    plots["strip_tail"] = _save_fig(fig, "strip_tail.png")

    # 6. Smooth Break-Even Crossover Plot (Floor vs. Single-Pod HPA at T*)
    fig, ax = _strip_fig(2.38, 0.44)
    tx = np.linspace(1, 20, 200)
    c_floor = np.full_like(tx, 38.0)
    c_react = 82.0 - 4.0 * tx  # Starts at 78 (tx=1), crosses 38 at tx=11.0
    ax.fill_between(tx[tx <= 11.0], c_floor[tx <= 11.0], c_react[tx <= 11.0], color="#D1FAE5", alpha=0.80)
    ax.plot(tx, c_floor, color=SAGE, lw=1.8)
    ax.plot(tx, c_react, color=INDIGO, ls="--", lw=1.7)
    ax.scatter([11.0], [38.0], color=NAVY_DARK, s=26, zorder=5)
    ax.scatter([11.0], [38.0], color="#FFFFFF", s=7, zorder=6)
    ax.text(1.35, 83, "Floor wins (≤ T*)", fontsize=6.9, fontweight="bold", color=SAGE)
    ax.text(11.6, 53, "T* = 7–13m", fontsize=7.0, fontweight="bold", color=NAVY_DARK)
    ax.set_xlim(1, 20)
    ax.set_ylim(6, 108)
    plots["strip_breakeven"] = _save_fig(fig, "strip_breakeven.png")

    return plots


# =====================================================================
# PART 2: NATIVE SHADOW-FREE POWERPOINT SHAPE & TYPOGRAPHY ENGINE
# =====================================================================
prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
slide = prs.slides.add_slide(prs.slide_layouts[6])
S = slide.shapes


def _strip_effects(shape):
    """Remove theme <p:style> AND force empty <a:effectLst/> so zero drop shadows appear."""
    el = shape._element
    st = el.find(qn("p:style"))
    if st is not None:
        el.remove(st)
    sp_pr = el.find(qn("p:spPr"))
    if sp_pr is not None:
        for eff in sp_pr.findall(qn("a:effectLst")):
            sp_pr.remove(eff)
        etree.SubElement(sp_pr, qn("a:effectLst"))


def box(x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        radius=0.06, grad=None, dash=None):
    shp = S.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = min(0.5, radius / max(0.01, min(w, h)))
    if grad:
        shp.fill.gradient()
        shp.fill.gradient_angle = grad[2] if len(grad) > 2 else 0
        stops = shp.fill.gradient_stops
        stops[0].color.rgb = rgb(grad[0])
        stops[0].position = 0.0
        stops[1].color.rgb = rgb(grad[1])
        stops[1].position = 1.0
    elif fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(lw)
        if dash:
            shp.line.dash_style = dash
    else:
        shp.line.fill.background()
    _strip_effects(shp)
    shp.text_frame.text = ""
    return shp


def text(target, paras, size=10.4, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, margins=(0.02, 0.01, 0.02, 0.01), spacing=1.05):
    if isinstance(target, tuple):
        x, y, w, h = target
        shp = S.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        _strip_effects(shp)
    else:
        shp = target
    tf = shp.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.vertical_anchor = anchor
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (Inches(m) for m in margins)
    for idx, para in enumerate(paras):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        if isinstance(para, str):
            para = [(para, {})]
        for txt, st in para:
            r = p.add_run()
            r.text = txt
            f = r.font
            f.name = st.get("font", FONT)
            f.size = Pt(st.get("size", size))
            f.bold = st.get("bold", False)
            f.italic = st.get("italic", False)
            f.color.rgb = rgb(st.get("color", color))
            if st.get("sub"):
                r._r.get_or_add_rPr().set("baseline", "-25000")
            elif st.get("sup"):
                r._r.get_or_add_rPr().set("baseline", "30000")
    return shp


def arrow(x1, y1, x2, y2, color=SLATE, lw=1.6, dash=None):
    c = S.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    _strip_effects(c)
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    if dash:
        c.line.dash_style = dash
    ln = c.line._get_or_add_ln()
    el = ln.find(qn("a:tailEnd"))
    if el is None:
        el = etree.SubElement(ln, qn("a:tailEnd"))
    el.set("type", "triangle")
    el.set("w", "med")
    el.set("len", "med")
    return c


def pill(x, y, w, h, label, bg="#FFFFFF", border=BORDER, fg=INK, size=9.2, bold=True):
    b = box(x, y, w, h, fill=bg, line=border, lw=0.95, radius=h / 2)
    text(b, [[(label, {"bold": bold, "color": fg, "size": size})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0.02, 0, 0.02, 0), spacing=0.95)
    return b


def pic(path: str, x: float, y: float, w: float | None = None, h: float | None = None):
    shp = S.add_picture(path, Inches(x), Inches(y),
                        width=Inches(w) if w else None,
                        height=Inches(h) if h else None)
    _strip_effects(shp)
    return shp


# =====================================================================
# BUILD ASSETS & ASSEMBLE SLIDE
# =====================================================================
ICONS = build_icons()
PLOTS = build_mini_plots()

# Canvas
box(0, 0, W, H, fill="#FFFFFF", shape=MSO_SHAPE.RECTANGLE)

# Top Editorial Header Ribbon (tight 0.06 in outer margin for flush IEEE textwidth alignment)
box(0.06, 0.06, W - 0.12, 0.48, grad=(NAVY_DARK, NAVY_MID, 0), radius=0.07)
pic(ICONS["k8s_header"], 0.18, 0.14, w=0.32, h=0.32)
text((0.58, 0.06, 7.60, 0.48),
     [[("Calibrated Kubernetes Autoscaling Benchmark Architecture", {"bold": True, "color": "#FFFFFF", "size": 15.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pill(8.46, 0.15, 1.38, 0.30, "21 Policies", bg="#1E3A5F", border="#60A5FA", fg="#E0F2FE", size=10.6)
pill(9.92, 0.15, 2.30, 0.30, "515 Unified 4-vCPU Runs", bg="#1E3A5F", border="#60A5FA", fg="#E0F2FE", size=10.6)

PX = 0.06
PW = 8.98
RX = 9.18
RW = W - RX - 0.06  # 3.16 in

# =====================================================================
# PLANE I: SINGLE-ARM AUTOSCALING CONTROL PLANE (Soft Indigo Highlight)
# =====================================================================
L1Y, L1H = 0.62, 2.16
box(PX, L1Y, PW, L1H, fill=INDIGO_PLANE, line=INDIGO_BD, lw=1.1, radius=0.08)
pic(ICONS["sliders"], PX + 0.11, L1Y + 0.06, w=0.22, h=0.22)
text((PX + 0.39, L1Y + 0.04, 5.90, 0.26),
     [[("I. SINGLE-ARM AUTOSCALING CONTROL PLANE", {"bold": True, "color": NAVY, "size": 11.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pill(PX + PW - 2.68, L1Y + 0.06, 2.56, 0.23, "1 isolated controller active / run",
     bg="#FFFFFF", border=INDIGO_BD, fg=INDIGO, size=9.6)

CY1, CH1 = L1Y + 0.34, 1.72

# Card 1A: Reactive HPA
C1X, C1W = PX + 0.11, 2.98
box(C1X, CY1, C1W, CH1, fill="#FFFFFF", line="#D8E2F8", lw=1.05, radius=0.06)
pic(ICONS["gauge_indigo"], C1X + 0.10, CY1 + 0.08, w=0.26, h=0.26)
text((C1X + 0.41, CY1 + 0.07, 1.60, 0.28),
     [[("Reactive HPA", {"bold": True, "color": NAVY_DARK, "size": 12.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pill(C1X + C1W - 0.96, CY1 + 0.09, 0.86, 0.24, "15 s loop", bg=INDIGO_SOFT, border=INDIGO_BD, fg=INDIGO, size=9.4)
pic(PLOTS["strip_reactive"], C1X + 0.09, CY1 + 0.39, w=C1W - 0.18, h=0.46)
text((C1X + 0.09, CY1 + 0.89, C1W - 0.18, 0.78),
     [[("\u2022 Soft 50% [2] vs. ", {"color": SLATE, "size": 10.7}),
       ("Tuned 70%", {"bold": True, "color": INDIGO, "size": 10.7})],
      [("\u2022 50\u201380% frontier & 1-factor ablations", {"color": SLATE, "size": 10.6})],
      [("\u2022 Pre-warmed floor: ", {"color": SLATE, "size": 10.7}),
       ("R", {"bold": True, "color": SAGE, "size": 10.7}),
       ("min", {"sub": True, "bold": True, "color": SAGE, "size": 9.2}),
       (" \u2208 {5, 7} pods", {"bold": True, "color": SAGE, "size": 10.7})]],
     margins=(0, 0, 0, 0), spacing=1.08)

# Card 1B: Predictive PHPA
C2X, C2W = C1X + C1W + 0.12, 3.06
box(C2X, CY1, C2W, CH1, fill="#FFFFFF", line="#D8E2F8", lw=1.05, radius=0.06)
pic(ICONS["trend"], C2X + 0.10, CY1 + 0.08, w=0.26, h=0.26)
text((C2X + 0.41, CY1 + 0.07, 1.66, 0.28),
     [[("Predictive PHPA", {"bold": True, "color": NAVY_DARK, "size": 12.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pill(C2X + C2W - 1.00, CY1 + 0.09, 0.90, 0.24, "10 / 15 s", bg=TEAL_SOFT, border=TEAL_BD, fg=TEAL, size=9.4)
pic(PLOTS["strip_predictive"], C2X + 0.09, CY1 + 0.39, w=C2W - 0.18, h=0.46)
text((C2X + 0.09, CY1 + 0.89, C2W - 0.18, 0.78),
     [[("\u2022 Holt\u2013Winters [2] (50%, m=6)", {"bold": True, "color": INK, "size": 10.6})],
      [("\u2022 Retuned HW (70%, m=8) & 15 s sync", {"color": SLATE, "size": 10.6})],
      [("\u2022 ", {"color": SLATE, "size": 10.6}),
       ("Linear PHPA", {"bold": True, "color": TEAL, "size": 10.6}),
       (" (50% / 70%, 20 s ahead)", {"color": SLATE, "size": 10.5})]],
     margins=(0, 0, 0, 0), spacing=1.08)

# Card 1C: Static Oracle
C3X, C3W = C2X + C2W + 0.12, 2.48
box(C3X, CY1, C3W, CH1, fill="#FFFFFF", line="#D8E2F8", lw=1.05, radius=0.06)
pic(ICONS["lock"], C3X + 0.10, CY1 + 0.08, w=0.26, h=0.26)
text((C3X + 0.40, CY1 + 0.07, 1.34, 0.28),
     [[("Static Oracle", {"bold": True, "color": NAVY_DARK, "size": 12.0})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pill(C3X + C3W - 0.74, CY1 + 0.09, 0.64, 0.24, "Fixed", bg="#F1F5F9", border=BORDER, fg=SLATE, size=9.4)
pic(PLOTS["strip_oracle"], C3X + 0.09, CY1 + 0.39, w=C3W - 0.18, h=0.46)
text((C3X + 0.09, CY1 + 0.89, C3W - 0.18, 0.78),
     [[("\u2022 6 pods (seasonal) \u00b7 8 (burst)", {"bold": True, "color": INK, "size": 10.6})],
      [("\u2022 Retrospective HW-mean cap", {"color": SLATE, "size": 10.6})],
      [("\u2022 Isolates pod startup lag", {"italic": True, "bold": True, "color": INDIGO, "size": 10.6})]],
     margins=(0, 0, 0, 0), spacing=1.08)

# =====================================================================
# CLOSED-LOOP BUS (PLANE I <-> PLANE II) — Unbroken Arrows + Side Pills
# =====================================================================
BUS1_Y = L1Y + L1H
L2Y = BUS1_Y + 0.36

dn_x = 3.25
arrow(dn_x, BUS1_Y + 0.02, dn_x, L2Y - 0.02, color=INDIGO, lw=2.0)
pill(dn_x + 0.12, BUS1_Y + 0.055, 2.54, 0.25, "Desired Replicas (1\u201320 pods)",
     bg=INDIGO_SOFT, border=INDIGO_BD, fg=INDIGO, size=10.0)

up_x = 8.58
arrow(up_x, L2Y - 0.02, up_x, BUS1_Y + 0.02, color=TEAL, lw=2.0)
pill(up_x - 2.34, BUS1_Y + 0.055, 2.22, 0.25, "15 s Pod CPU Utilization",
     bg=TEAL_SOFT, border=TEAL_BD, fg=TEAL, size=10.0)

# =====================================================================
# PLANE II: CLUSTER & WORKLOAD EXECUTION (Soft Teal Highlight — Hero)
# =====================================================================
L2H = 2.26
box(PX, L2Y, PW, L2H, fill=TEAL_PLANE, line=TEAL_BD, lw=1.15, radius=0.08)
pic(ICONS["server"], PX + 0.11, L2Y + 0.06, w=0.22, h=0.22)
text((PX + 0.39, L2Y + 0.04, PW - 0.50, 0.26),
     [[("II. OPEN-LOOP WORKLOAD INJECTION & UNIFIED 4-vCPU KIND CLUSTER", {"bold": True, "color": NAVY, "size": 11.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

CY2, CH2 = L2Y + 0.34, 1.82

# Card 2A: Open-Loop Load Client
W2X, W2W = PX + 0.11, 2.48
box(W2X, CY2, W2W, CH2, fill="#FFFFFF", line="#CBE8E2", lw=1.05, radius=0.06)
pic(ICONS["traffic"], W2X + 0.09, CY2 + 0.08, w=0.25, h=0.25)
text((W2X + 0.38, CY2 + 0.07, W2W - 0.44, 0.27),
     [[("Open-Loop Load Client", {"bold": True, "color": NAVY_DARK, "size": 11.8})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pic(PLOTS["strip_workloads"], W2X + 0.09, CY2 + 0.38, w=W2W - 0.18, h=0.52)
text((W2X + 0.09, CY2 + 0.94, W2W - 0.18, 0.50),
     [[("6 D1 patterns + 3 real traces", {"bold": True, "color": INK, "size": 10.6})],
      [("NASA \u00b7 Alibaba \u00b7 Azure LLM", {"bold": True, "color": INDIGO, "size": 10.4})]],
     margins=(0, 0, 0, 0), spacing=1.06)
pill(W2X + 0.09, CY2 + 1.46, W2W - 0.18, 0.26, "Dispatch guard: p99 \u2264 100 ms",
     bg=ROSE_SOFT, border=ROSE_BD, fg=ROSE, size=9.6)

# Card 2B: Kubernetes Pod Fleet (Hero Centerpiece)
K2X, K2W = W2X + W2W + 0.18, 4.02
box(K2X, CY2, K2W, CH2, fill="#FFFFFF", line=TEAL_BRIGHT, lw=1.2, radius=0.06)
pic(ICONS["k8s_indigo"], K2X + 0.10, CY2 + 0.08, w=0.24, h=0.24)
text((K2X + 0.39, CY2 + 0.07, 2.54, 0.26),
     [[("kind v1.32.2: php-apache", {"bold": True, "color": NAVY_DARK, "size": 12.0})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pill(K2X + K2W - 1.10, CY2 + 0.08, 1.00, 0.24, "1\u201320 Pods", bg=TEAL_SOFT, border=TEAL_BD, fg=TEAL, size=9.4)

# Active / Pre-warmed Ready Pool grouping tray
TRAY_X, TRAY_Y, TRAY_W, TRAY_H = K2X + 0.09, CY2 + 0.37, 2.30, 1.03
box(TRAY_X, TRAY_Y, TRAY_W, TRAY_H, fill=SAGE_PLANE, line=SAGE_BD, lw=0.95, radius=0.05)
text((TRAY_X + 0.07, TRAY_Y + 0.02, TRAY_W - 0.14, 0.17),
     [[("READY / PRE-WARMED FLOOR POOL", {"bold": True, "color": SAGE, "size": 8.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

ready_pods = [("Pod 1", 0.68, INDIGO), ("Pod 2", 0.74, INDIGO), ("Pod 3", 0.88, ROSE)]
for k, (plbl, util, bcol) in enumerate(ready_pods):
    px = TRAY_X + 0.07 + k * 0.73
    py = TRAY_Y + 0.21
    pw, ph = 0.68, 0.75
    box(px, py, pw, ph, fill="#FFFFFF", line=BORDER, lw=0.9, radius=0.04)
    box(px + pw - 0.11, py + 0.07, 0.06, 0.06, fill=SAGE, shape=MSO_SHAPE.OVAL)
    text((px + 0.05, py + 0.03, 0.50, 0.16), [[(plbl, {"bold": True, "color": INK, "size": 9.1})]],
         anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    pic(ICONS["pod_cube"], px + 0.06, py + 0.23, w=0.20, h=0.20)
    text((px + 0.27, py + 0.23, 0.37, 0.20), [[("php", {"bold": True, "color": TEAL, "size": 8.8})]],
         anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    box(px + 0.06, py + 0.57, pw - 0.12, 0.09, fill=BORDER_LIGHT, radius=0.02)
    box(px + 0.06, py + 0.57, (pw - 0.12) * util, 0.09, fill=bcol, radius=0.02)

# Cold-Start Pod (+k) in Soft Amber Highlight
CP_X, CP_Y, CP_W, CP_H = TRAY_X + TRAY_W + 0.08, TRAY_Y + 0.21, 0.74, 0.75
text((CP_X - 0.03, TRAY_Y + 0.02, 0.80, 0.17),
     [[("COLD START", {"bold": True, "color": AMBER, "size": 8.2})]],
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
box(CP_X, CP_Y, CP_W, CP_H, fill=AMBER_SOFT, line=AMBER_LINE, lw=1.05, radius=0.04, dash=MSO_LINE.DASH)
box(CP_X + CP_W - 0.11, CP_Y + 0.07, 0.06, 0.06, fill=AMBER_LINE, shape=MSO_SHAPE.OVAL)
text((CP_X + 0.05, CP_Y + 0.03, 0.56, 0.16), [[("Pod +k", {"bold": True, "color": AMBER, "size": 9.1})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pic(ICONS["clock"], CP_X + 0.07, CP_Y + 0.23, w=0.20, h=0.20)
text((CP_X + 0.29, CP_Y + 0.23, 0.40, 0.20), [[("Init", {"bold": True, "color": AMBER, "size": 8.8})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
box(CP_X + 0.06, CP_Y + 0.57, CP_W - 0.12, 0.09, fill="#FDE68A", radius=0.02)
box(CP_X + 0.06, CP_Y + 0.57, (CP_W - 0.12) * 0.35, 0.09, fill=AMBER_LINE, radius=0.02)

# Ghosted Elastic Max Slot (..20)
MX_X, MX_W = CP_X + CP_W + 0.08, 0.62
box(MX_X, CP_Y, MX_W, CP_H, fill=SURFACE, line=BORDER, lw=0.95, radius=0.04, dash=MSO_LINE.DASH)
text((MX_X, CP_Y + 0.14, MX_W, 0.48),
     [[("..20", {"bold": True, "color": SUBTLE, "size": 11.4})],
      [("Max", {"color": SUBTLE, "size": 9.0})]],
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0), spacing=0.95)

# Bottom Cold-Start & Quota Spec Pills inside Hero Card
pill(K2X + 0.09, CY2 + 1.47, 2.30, 0.26, "Cold start: 5 / 15 / 25 s + U/LogN",
     bg=AMBER_SOFT, border=AMBER_BD, fg=AMBER, size=9.4)
pill(K2X + 2.45, CY2 + 1.47, 1.48, 0.26, "200m / 500m CPU",
     bg=SURFACE, border=BORDER, fg=SLATE, size=9.4)

# Card 2C: Structured 2-Tier Telemetry & Host Stack
S2X, S2W = K2X + K2W + 0.18, 1.94
box(S2X, CY2, S2W, CH2, fill="#FFFFFF", line="#CBE8E2", lw=1.05, radius=0.06)
text((S2X + 0.10, CY2 + 0.07, S2W - 0.20, 0.25),
     [[("Telemetry & Host", {"bold": True, "color": NAVY_DARK, "size": 11.8})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

# Sub-widget 1: Metrics Server
box(S2X + 0.08, CY2 + 0.37, S2W - 0.16, 0.65, fill=TEAL_PLANE, line=TEAL_BD, lw=0.9, radius=0.05)
pic(ICONS["pulse"], S2X + 0.14, CY2 + 0.44, w=0.22, h=0.22)
text((S2X + 0.39, CY2 + 0.42, S2W - 0.48, 0.24),
     [[("Metrics Server", {"bold": True, "color": TEAL, "size": 10.6})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((S2X + 0.14, CY2 + 0.70, S2W - 0.26, 0.28),
     [[("15 s CPU window (v0.7.1)", {"color": SLATE, "size": 9.5})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

# Sub-widget 2: Linux Host Probe
box(S2X + 0.08, CY2 + 1.08, S2W - 0.16, 0.64, fill=SURFACE, line=BORDER, lw=0.9, radius=0.05)
pic(ICONS["chip"], S2X + 0.14, CY2 + 1.14, w=0.22, h=0.22)
text((S2X + 0.39, CY2 + 1.12, S2W - 0.48, 0.24),
     [[("4-vCPU / 7.6 GiB", {"bold": True, "color": NAVY, "size": 10.4})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((S2X + 0.14, CY2 + 1.40, S2W - 0.26, 0.28),
     [[("5 s host load & RAM", {"color": SLATE, "size": 9.5})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

# Horizontal arrows across Plane II
arrow(W2X + W2W + 0.01, CY2 + CH2 / 2, K2X - 0.01, CY2 + CH2 / 2, color=INDIGO, lw=1.7)
arrow(K2X + K2W + 0.01, CY2 + CH2 / 2, S2X - 0.01, CY2 + CH2 / 2, color=TEAL, lw=1.7)

# =====================================================================
# TELEMETRY EXPORT BUS (PLANE II -> PLANE III) — Unbroken Arrows + Side Pills
# =====================================================================
BUS2_Y = L2Y + L2H
L3Y = BUS2_Y + 0.36

lx_out = 0.62
arrow(lx_out, BUS2_Y + 0.02, lx_out, L3Y - 0.02, color=INDIGO, lw=2.0)
pill(lx_out + 0.12, BUS2_Y + 0.055, 2.42, 0.25, "HTTP Logs (p95 / p99 / SLOs)",
     bg=INDIGO_SOFT, border=INDIGO_BD, fg=INDIGO, size=9.8)

rx_out = 8.58
arrow(rx_out, BUS2_Y + 0.02, rx_out, L3Y - 0.02, color=TEAL, lw=2.0)
pill(rx_out - 2.58, BUS2_Y + 0.055, 2.46, 0.25, "Pod, CPU & Host Logs (5 s)",
     bg=TEAL_SOFT, border=TEAL_BD, fg=TEAL, size=9.8)

# =====================================================================
# PLANE III: INTEGRITY GATE & EVALUATION (Soft Sage-Emerald Highlight)
# =====================================================================
L3H = 1.56
box(PX, L3Y, PW, L3H, fill=SAGE_PLANE, line=SAGE_BD, lw=1.1, radius=0.08)
pic(ICONS["shield"], PX + 0.11, L3Y + 0.05, w=0.22, h=0.22)
text((PX + 0.39, L3Y + 0.03, PW - 0.50, 0.25),
     [[("III. AUTOMATED INTEGRITY VERIFICATION GATE & STATISTICAL QOS EVALUATION", {"bold": True, "color": NAVY, "size": 11.1})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

CY3, CH3 = L3Y + 0.31, 1.16

# Card 3A: 15-Check Integrity Gate (Soft Highlight Rows)
E1X, E1W = PX + 0.11, 2.92
box(E1X, CY3, E1W, CH3, fill="#FFFFFF", line="#CDE8D6", lw=1.05, radius=0.06)
text((E1X + 0.10, CY3 + 0.05, E1W - 0.20, 0.23),
     [[("15-Check Integrity Gate", {"bold": True, "color": NAVY_DARK, "size": 11.7})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

gate_specs = [
    (ROSE_SOFT, ROSE_BD, ROSE, "7 Client Checks", "REJECT"),
    (AMBER_SOFT, AMBER_BD, AMBER, "8 Cluster Checks", "INCONCL."),
    (SAGE_SOFT, SAGE_BD, SAGE, "515 / 515 Main Runs", "ACCEPT"),
]
for idx, (r_bg, r_bd, r_col, left_txt, right_txt) in enumerate(gate_specs):
    ry = CY3 + 0.32 + idx * 0.265
    box(E1X + 0.09, ry, E1W - 0.18, 0.225, fill=r_bg, line=r_bd, lw=0.85, radius=0.04)
    box(E1X + 0.15, ry + 0.075, 0.07, 0.07, fill=r_col, shape=MSO_SHAPE.OVAL)
    text((E1X + 0.26, ry, 1.72, 0.225),
         [[(left_txt, {"bold": idx == 2, "color": INK, "size": 10.0})]],
         anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    text((E1X + E1W - 1.02, ry, 0.88, 0.225),
         [[(f"\u2192 {right_txt}", {"bold": True, "color": r_col, "size": 9.8})]],
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

# Card 3B: Tail QoS & Efficiency (Integrated Smooth Density Plot)
E2X, E2W = E1X + E1W + 0.16, 2.90
box(E2X, CY3, E2W, CH3, fill="#FFFFFF", line="#CDE8D6", lw=1.05, radius=0.06)
text((E2X + 0.10, CY3 + 0.04, E2W - 0.20, 0.22),
     [[("Tail QoS & Efficiency", {"bold": True, "color": NAVY_DARK, "size": 11.7})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pic(PLOTS["strip_tail"], E2X + 0.09, CY3 + 0.27, w=E2W - 0.18, h=0.40)
text((E2X + 0.09, CY3 + 0.69, E2W - 0.18, 0.44),
     [[("\u2022 HTTP-200 p95 / p99 / p99.9 & 3 SLOs", {"color": INK, "size": 10.1})],
      [("\u2022 ", {"color": SLATE, "size": 10.1}),
       ("REI & SLO-feasible REI", {"bold": True, "color": TEAL, "size": 10.1}),
       ("\u03b5", {"sub": True, "bold": True, "color": TEAL, "size": 8.6}),
       (" \u00b7 2-way ANOVA", {"color": SLATE, "size": 10.1})]],
     margins=(0, 0, 0, 0), spacing=1.05)

# Card 3C: Key Regime Tradeoffs (Integrated Break-Even Plot)
E3X, E3W = E2X + E2W + 0.16, 2.62
box(E3X, CY3, E3W, CH3, fill="#FFFFFF", line="#CDE8D6", lw=1.05, radius=0.06)
text((E3X + 0.10, CY3 + 0.04, E3W - 0.20, 0.22),
     [[("Regime Decision Rules", {"bold": True, "color": NAVY_DARK, "size": 11.7})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
pic(PLOTS["strip_breakeven"], E3X + 0.09, CY3 + 0.27, w=E3W - 0.18, h=0.40)
text((E3X + 0.09, CY3 + 0.69, E3W - 0.18, 0.44),
     [[("Seasonal: ", {"bold": True, "color": INDIGO, "size": 10.0}), ("70\u201375% reactive band", {"color": INK, "size": 10.0})],
      [("Burst: ", {"bold": True, "color": SAGE, "size": 10.0}), ("min-5 (0% err; T* 7\u201313m)", {"color": INK, "size": 10.0})]],
     margins=(0, 0, 0, 0), spacing=1.05)

arrow(E1X + E1W + 0.01, CY3 + CH3 / 2, E2X - 0.01, CY3 + CH3 / 2, color=SAGE, lw=1.6)
arrow(E2X + E2W + 0.01, CY3 + CH3 / 2, E3X - 0.01, CY3 + CH3 / 2, color=SAGE, lw=1.6)

# =====================================================================
# RIGHT PANEL: EMPIRICAL EVIDENCE CORPUS (No redundant bottom summary box)
# =====================================================================
RH = (L3Y + L3H) - L1Y
box(RX, L1Y, RW, RH, fill="#FFFFFF", line=BORDER, lw=1.15, radius=0.08)
box(RX, L1Y, RW, 0.42, grad=(NAVY_DARK, NAVY_MID, 0), radius=0.07)
pic(ICONS["database"], RX + 0.14, L1Y + 0.09, w=0.24, h=0.24)
text((RX + 0.44, L1Y, RW - 0.52, 0.42),
     [[("Empirical Evidence Corpus", {"bold": True, "color": "#FFFFFF", "size": 12.4})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

corpus_rows = [
    ("01", "Core & Ablations", "155 runs", INDIGO_SOFT, INDIGO_BD, INDIGO,
     "Unified 4-vCPU VM", TEAL, "Phases A\u2013F, floor & oracle"),
    ("02", "Extended Suite", "184 runs", INDIGO_SOFT, INDIGO_BD, INDIGO,
     "Unified 4-vCPU VM", TEAL, "15 s sync, Linear, Azure, lag"),
    ("03", "R2 Expansion", "176 runs", INDIGO_SOFT, INDIGO_BD, INDIGO,
     "Unified 4-vCPU VM", TEAL, "50\u201380% frontier, ANOVA, U/LogN"),
    ("04", "Cross-Host & Hist.", "22 + 18", "#F1F5F9", BORDER, SLATE,
     "8-vCPU / WSL2 Host", MUTED, "Multi-pattern bridge + 120 s"),
    ("05", "Offline Audits", "600 + 42", SAGE_SOFT, SAGE_BD, SAGE,
     "Rolling Splits", SAGE, "D1 / NASA / Alibaba MAE & D2"),
]

cy = L1Y + 0.52
ch = 1.12
cg = 0.11
for idx, title, badge, p_bg, p_bd, p_fg, host_lbl, host_col, desc in corpus_rows:
    box(RX + 0.10, cy, RW - 0.20, ch, fill=SURFACE, line=BORDER_LIGHT, lw=1.0, radius=0.06)
    box(RX + 0.18, cy + 0.12, 0.28, 0.26, fill=NAVY, radius=0.04)
    text((RX + 0.18, cy + 0.12, 0.28, 0.26),
         [[(idx, {"bold": True, "color": "#FFFFFF", "size": 9.8})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    text((RX + 0.52, cy + 0.11, 1.62, 0.28),
         [[(title, {"bold": True, "color": INK, "size": 11.5})]],
         anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    pill(RX + RW - 1.04, cy + 0.12, 0.86, 0.26, badge, bg=p_bg, border=p_bd, fg=p_fg, size=9.8)
    text((RX + 0.18, cy + 0.47, RW - 0.36, 0.58),
         [[(host_lbl, {"bold": True, "color": host_col, "size": 10.3})],
          [(desc, {"color": SLATE, "size": 10.4})]],
         margins=(0, 0, 0, 0), spacing=1.08)
    cy += ch + cg

arrow(PX + PW + 0.01, L2Y + L2H / 2, RX - 0.01, L2Y + L2H / 2, color=NAVY, lw=1.8)

prs.save(OUT)
print("wrote", OUT)
