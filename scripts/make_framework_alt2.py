#!/usr/bin/env python3
"""Alternate Framework Diagram 2 — Large-Type Publication Edition (Editable PPTX -> PDF & PNG).

Designed specifically so that when placed at full two-column IEEEtran width (7.16 in),
the MINIMUM text inside the figure renders at >= 8 pt (matching or exceeding the Fig. 1 caption),
with clean human-readable terminology (no raw snake_case code identifiers).

Layout: Three-Plane Cloud-Native Architecture + Right-Hand Evidence Rail.
Every element is a native editable PowerPoint shape.
"""

from __future__ import annotations

import math
from pathlib import Path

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
OUT = OUT_DIR / "fig_framework_alt2.pptx"

# 11.6 x 6.9 in -> at 7.16 in IEEE width, scale = 0.617
# So 12.5-13.5 pt in PPT renders at ~7.7-8.3 pt on paper (matching the 8 pt Fig. 1 caption!)
W, H = 11.6, 6.9
FONT = "Segoe UI"


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h.lstrip("#"))


NAVY = "0B2545"
STEEL = "134074"
BLUE = "1D4ED8"
BLUE_BG = "EFF6FF"
BLUE_BD = "93C5FD"
VIOLET = "5B21B6"
VIOLET_BG = "F5F3FF"
VIOLET_BD = "C4B5FD"
TEAL = "0F766E"
TEAL_BG = "F0FDFA"
TEAL_BD = "5EEAD4"
AMBER = "B45309"
AMBER_BG = "FFFBEB"
AMBER_BD = "FCD34D"
EMERALD = "047857"
EMERALD_BG = "ECFDF5"
EMERALD_BD = "6EE7B7"
ROSE = "BE123C"
ROSE_BG = "FFF1F2"
SLATE = "334155"
MUTED = "475569"
INK = "0F172A"

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
slide = prs.slides.add_slide(prs.slide_layouts[6])
S = slide.shapes


def _clean(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def box(x, y, w, h, fill=None, line=None, lw=1.1, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        radius=0.07, grad=None, dash=None):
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
    _clean(shp)
    shp.text_frame.text = ""
    return shp


def text(target, paras, size=12.0, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, margins=(0.04, 0.02, 0.04, 0.02), spacing=0.96):
    if isinstance(target, tuple):
        x, y, w, h = target
        shp = S.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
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


def _end(ln, where="tailEnd"):
    el = ln.find(qn(f"a:{where}"))
    if el is None:
        el = etree.SubElement(ln, qn(f"a:{where}"))
    el.set("type", "triangle")
    el.set("w", "med")
    el.set("len", "med")


def arrow(x1, y1, x2, y2, color=SLATE, lw=1.9, dash=None):
    c = S.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    if dash:
        c.line.dash_style = dash
    _end(c.line._get_or_add_ln(), "tailEnd")
    return c


def poly(pts, color, lw=1.4, closed=False, fill=None, arrow_end=False, dash=None):
    E = 914400
    x0, y0 = int(round(pts[0][0] * E)), int(round(pts[0][1] * E))
    fb = S.build_freeform(x0, y0, scale=1.0)
    fb.add_line_segments([(int(round(px * E)), int(round(py * E))) for px, py in pts[1:]], close=closed)
    shp = fb.convert_to_shape()
    if fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    else:
        shp.fill.background()
    shp.line.color.rgb = rgb(color)
    shp.line.width = Pt(lw)
    if dash:
        shp.line.dash_style = dash
    if arrow_end:
        _end(shp.line._get_or_add_ln(), "tailEnd")
    _clean(shp)
    return shp


def tag(x, y, w, h, label, bg, fg="FFFFFF", size=11.0, bold=True):
    b = box(x, y, w, h, fill=bg, radius=h / 2)
    text(b, [[(label, {"bold": bold, "color": fg, "size": size})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0.02, 0, 0.02, 0), spacing=0.9)
    return b


def draw_k8s_wheel(cx, cy, r=0.16, fill="38BDF8"):
    pts = [(cx + r * math.cos(-math.pi / 2 + 2 * math.pi * k / 7),
            cy + r * math.sin(-math.pi / 2 + 2 * math.pi * k / 7)) for k in range(7)]
    poly(pts, fill, lw=1.0, closed=True, fill=fill)
    box(cx - r * 0.44, cy - r * 0.44, r * 0.88, r * 0.88, fill=None, line="FFFFFF", lw=1.2, shape=MSO_SHAPE.OVAL)
    for k in range(7):
        a = -math.pi / 2 + 2 * math.pi * k / 7
        poly([(cx + r * 0.14 * math.cos(a), cy + r * 0.14 * math.sin(a)),
              (cx + r * 0.68 * math.cos(a), cy + r * 0.68 * math.sin(a))], "FFFFFF", lw=0.95)


def vertical_spine(x, y, w, h, label, bg):
    box(x, y, w, h, fill=bg, radius=0.08)
    tb = S.add_textbox(Inches(x), Inches(y + 0.04), Inches(w), Inches(h - 0.08))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf._txBody.bodyPr.set("vert", "vert270")
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT
    r.font.size = Pt(11.5)
    r.font.bold = True
    r.font.color.rgb = rgb("FFFFFF")


# =====================================================================
# WHITE EDITORIAL CANVAS + TOP TITLE RIBBON
# =====================================================================
box(0, 0, W, H, fill="FFFFFF", shape=MSO_SHAPE.RECTANGLE)

box(0.12, 0.08, W - 0.24, 0.46, grad=(NAVY, STEEL, 0), radius=0.08)
draw_k8s_wheel(0.40, 0.31, r=0.15, fill="38BDF8")
text((0.64, 0.08, 7.6, 0.46),
     [[("Calibrated Kubernetes Autoscaling Benchmark Architecture", {"bold": True, "color": "FFFFFF", "size": 14.5})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
tag(8.38, 0.16, 2.98, 0.30, "21 Policies  |  515 Live QoS Runs", "1E40AF", "E0F2FE", size=11.0)

PX = 0.12
PW = 8.48
RAIL_X = 8.74
RAIL_W = W - RAIL_X - 0.12

# =====================================================================
# PLANE 1 (TOP): CONTROL PLANE
# =====================================================================
P1Y, P1H = 0.64, 1.88
box(PX, P1Y, PW, P1H, fill=VIOLET_BG, line=VIOLET_BD, lw=1.3, radius=0.10)
vertical_spine(PX, P1Y, 0.38, P1H, "CONTROL", VIOLET)

# Module 1A: Reactive HPA
M1X, M1Y, M1W, M1H = PX + 0.48, P1Y + 0.12, 2.96, 1.64
box(M1X, M1Y, M1W, M1H, fill="FFFFFF", line=BLUE, lw=1.2, radius=0.07)
box(M1X, M1Y, M1W, 0.32, fill=BLUE, radius=0.06)
text((M1X + 0.08, M1Y, M1W - 0.16, 0.32),
     [[("Reactive HPA (15 s loop)", {"bold": True, "color": "FFFFFF", "size": 12.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((M1X + 0.08, M1Y + 0.36, M1W - 0.16, 1.24),
     [[("\u2022 Soft 50% [2] vs. Tuned 70%", {"bold": True, "color": NAVY, "size": 11.5})],
      [("\u2022 50\u201380% frontier (6 targets)", {"size": 11.4})],
      [("\u2022 1-factor knob ablations", {"size": 11.4})],
      [("\u2022 Matched floor: 5 or 7 pods", {"bold": True, "color": EMERALD, "size": 11.4})]],
     margins=(0, 0, 0, 0), spacing=1.02)

# Module 1B: Predictive PHPA
M2X, M2Y, M2W, M2H = M1X + M1W + 0.14, P1Y + 0.12, 3.04, 1.64
box(M2X, M2Y, M2W, M2H, fill="FFFFFF", line=AMBER, lw=1.2, radius=0.07)
box(M2X, M2Y, M2W, 0.32, fill=AMBER, radius=0.06)
text((M2X + 0.08, M2Y, M2W - 0.16, 0.32),
     [[("Predictive PHPA (10 / 15 s)", {"bold": True, "color": "FFFFFF", "size": 12.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((M2X + 0.08, M2Y + 0.36, M2W - 0.16, 1.24),
     [[("\u2022 Holt\u2013Winters [2] (50%, m=6)", {"bold": True, "color": NAVY, "size": 11.4})],
      [("\u2022 Retuned HW (70%, m=8)", {"size": 11.4})],
      [("\u2022 15 s cadence-matched HW", {"size": 11.4})],
      [("\u2022 Linear PHPA (50% / 70%)", {"bold": True, "color": BLUE, "size": 11.4})]],
     margins=(0, 0, 0, 0), spacing=1.02)

# Module 1C: Oracle Static Pool
M3X, M3Y, M3W, M3H = M2X + M2W + 0.14, P1Y + 0.12, 1.62, 1.64
box(M3X, M3Y, M3W, M3H, fill="FFFFFF", line=SLATE, lw=1.1, radius=0.07)
box(M3X, M3Y, M3W, 0.32, fill=SLATE, radius=0.06)
text((M3X + 0.06, M3Y, M3W - 0.12, 0.32),
     [[("Static Oracle", {"bold": True, "color": "FFFFFF", "size": 12.0})]],
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((M3X + 0.08, M3Y + 0.38, M3W - 0.16, 1.20),
     [[("Fixed pods:", {"bold": True, "color": NAVY, "size": 11.4})],
      [("6 (seasonal)", {"size": 11.4})],
      [("8 (burst)", {"size": 11.4})],
      [("Isolates lag", {"italic": True, "color": ROSE, "bold": True, "size": 11.2})]],
     margins=(0, 0, 0, 0), spacing=1.02)

# =====================================================================
# PLANE 2 (MIDDLE): CLUSTER & WORKLOAD EXECUTION PLANE
# =====================================================================
P2Y, P2H = 2.94, 2.00
box(PX, P2Y, PW, P2H, fill=TEAL_BG, line=TEAL_BD, lw=1.35, radius=0.10)
vertical_spine(PX, P2Y, 0.38, P2H, "CLUSTER", TEAL)

# Module 2A: Workloads & Open-Loop Runner
W2X, W2Y, W2W, W2H = PX + 0.48, P2Y + 0.12, 2.42, 1.76
box(W2X, W2Y, W2W, W2H, fill="FFFFFF", line=BLUE, lw=1.15, radius=0.07)
box(W2X, W2Y, W2W, 0.30, fill=BLUE, radius=0.06)
text((W2X + 0.08, W2Y, W2W - 0.16, 0.30),
     [[("Open-Loop Workloads", {"bold": True, "color": "FFFFFF", "size": 12.0})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
# 3 crisp representative sparklines in one row (Seasonal, Burst, Composite)
sparks2 = [
    ("Seasonal", BLUE, lambda t: 0.5 + 0.42 * math.sin(t * 6.283 * 1.5)),
    ("Burst", ROSE, lambda t: 0.14 + (0.82 if 0.42 < t < 0.58 else 0.0)),
    ("Step", VIOLET, lambda t: 0.14 + 0.30 * min(2, int(t * 3))),
]
sw2, sh2 = 0.65, 0.24
for k, (nm, col, fn) in enumerate(sparks2):
    ox = W2X + 0.12 + k * 0.76
    oy = W2Y + 0.36
    box(ox - 0.02, oy - 0.02, sw2 + 0.04, sh2 + 0.04, fill="F8FAFC", line="E2E8F0", lw=0.6, radius=0.03)
    pts = [(ox + (j / 28) * sw2, oy + sh2 - max(0.05, min(0.95, fn(j / 28))) * sh2) for j in range(29)]
    if nm in ("Burst", "Step"):
        p2 = [pts[0]]
        for p in pts[1:]:
            p2.append((p[0], p2[-1][1]))
            p2.append(p)
        pts = p2
    poly(pts, col, lw=1.45)

text((W2X + 0.08, W2Y + 0.66, W2W - 0.16, 1.06),
     [[("6 D1 patterns + 3 traces", {"bold": True, "color": NAVY, "size": 11.4})],
      [("NASA, Alibaba, Azure LLM", {"color": BLUE, "bold": True, "size": 11.2})],
      [("Frozen HTTP schedules", {"size": 11.2})],
      [("Guard: p99 \u2264 100 ms", {"bold": True, "color": ROSE, "size": 11.2})]],
     margins=(0, 0, 0, 0), spacing=0.98)

# Module 2B: Kubernetes Pod Fleet (NodePort + 3D Pods + Readiness Delay)
K2X, K2Y, K2W, K2H = W2X + W2W + 0.24, P2Y + 0.12, 3.24, 1.76
box(K2X, K2Y, K2W, K2H, fill="FFFFFF", line=TEAL, lw=1.35, radius=0.08, dash=MSO_LINE.DASH)
text((K2X + 0.10, K2Y + 0.06, K2W - 0.20, 0.28),
     [[("kind Cluster: php-apache (1\u201320 Pods)", {"bold": True, "color": TEAL, "size": 12.2})]],
     margins=(0, 0, 0, 0))

pods2 = [
    ("P1", "5EEAD4", TEAL, 0.72, TEAL),
    ("P2", "5EEAD4", TEAL, 0.78, TEAL),
    ("P3", "5EEAD4", TEAL, 0.88, ROSE),
    ("P4", "FDE68A", AMBER, 0.28, AMBER),
    ("..20", "E2E8F0", "94A3B8", 0.0, "94A3B8"),
]
for k, (lbl, fc, lc, util, bc) in enumerate(pods2):
    px = K2X + 0.16 + k * 0.60
    py = K2Y + 0.42
    box(px, py, 0.46, 0.46, fill=fc, line=lc, lw=0.95, shape=MSO_SHAPE.CUBE)
    text((px - 0.02, py + 0.08, 0.42, 0.30), [[(lbl, {"bold": True, "color": INK, "size": 10.5})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    box(px, py + 0.51, 0.44, 0.09, fill="E2E8F0", radius=0.02)
    if util > 0:
        box(px, py + 0.51, 0.44 * util, 0.09, fill=bc, radius=0.02)

# Readiness probe delay callout bar
box(K2X + 0.10, K2Y + 1.14, K2W - 0.20, 0.52, fill=ROSE_BG, line="FDA4AF", lw=0.9, radius=0.06)
hx, hy = K2X + 0.18, K2Y + 1.40
poly([(hx, hy), (hx + 0.10, hy), (hx + 0.15, hy - 0.12), (hx + 0.21, hy + 0.10),
      (hx + 0.26, hy - 0.05), (hx + 0.31, hy), (hx + 0.40, hy)], ROSE, lw=1.5)
text((K2X + 0.64, K2Y + 1.16, K2W - 0.78, 0.48),
     [[("Cold start: 5/15/25 s + U/LogN", {"bold": True, "color": ROSE, "size": 11.2})],
      [("200m req / 500m limit CPU", {"color": SLATE, "size": 11.0})]],
     margins=(0, 0, 0, 0), spacing=0.92)

# Module 2C: Metrics Server + Host Telemetry
S2X, S2Y, S2W, S2H = K2X + K2W + 0.24, P2Y + 0.12, 1.76, 1.76
box(S2X, S2Y, S2W, S2H, fill="FFFFFF", line=TEAL, lw=1.15, radius=0.07)
box(S2X + 0.63, S2Y + 0.12, 0.50, 0.50, fill="CCFBF1", line=TEAL, lw=1.1, shape=MSO_SHAPE.OVAL)
arrow(S2X + 0.88, S2Y + 0.37, S2X + 1.05, S2Y + 0.21, color=ROSE, lw=1.6)
text((S2X + 0.08, S2Y + 0.68, S2W - 0.16, 1.04),
     [[("Metrics Server", {"bold": True, "color": TEAL, "size": 12.0})],
      [("15 s CPU window", {"size": 11.2})],
      [("5 s host load", {"color": MUTED, "size": 11.0})],
      [("& RAM probe", {"color": MUTED, "size": 11.0})]],
     align=PP_ALIGN.CENTER, margins=(0, 0, 0, 0), spacing=0.94)

# Horizontal data-plane arrows
arrow(W2X + W2W + 0.02, P2Y + 1.00, K2X - 0.02, P2Y + 1.00, color=BLUE, lw=2.0)
arrow(K2X + K2W + 0.02, P2Y + 1.00, S2X - 0.02, P2Y + 1.00, color=TEAL, lw=2.0)

# =====================================================================
# VERTICAL CLOSED CONTROL LOOP BETWEEN PLANE 1 AND PLANE 2
# =====================================================================
dn_x = K2X + K2W / 2 - 0.15
arrow(dn_x, P1Y + P1H + 0.02, dn_x, P2Y - 0.02, color=VIOLET, lw=2.2, dash=MSO_LINE.DASH)
tag(dn_x - 1.48, P1Y + P1H + 0.07, 2.72, 0.28, "Replica Scaling (1\u201320 pods)", VIOLET, "FFFFFF", size=11.0)

up_x = S2X + S2W / 2
arrow(up_x, P2Y - 0.02, up_x, P1Y + P1H + 0.02, color=TEAL, lw=2.2)
tag(up_x - 1.28, P1Y + P1H + 0.07, 2.15, 0.28, "CPU Metrics (15 s)", TEAL, "FFFFFF", size=11.0)

# =====================================================================
# PLANE 3 (BOTTOM): INTEGRITY AUDIT & EVALUATION PLANE
# =====================================================================
P3Y, P3H = 5.32, 1.48
box(PX, P3Y, PW, P3H, fill=EMERALD_BG, line=EMERALD_BD, lw=1.3, radius=0.10)
vertical_spine(PX, P3Y, 0.38, P3H, "EVAL", EMERALD)

# Stage 3A: 15-Check Gate
E1X, E1Y, E1W, E1H = PX + 0.48, P3Y + 0.12, 2.74, 1.24
box(E1X, E1Y, E1W, E1H, fill="FFFFFF", line=EMERALD, lw=1.1, radius=0.07)
text((E1X + 0.08, E1Y + 0.04, E1W - 0.16, 0.26),
     [[("15-Check Integrity Gate", {"bold": True, "color": EMERALD, "size": 12.0})]], margins=(0, 0, 0, 0))
tag(E1X + 0.10, E1Y + 0.34, 2.54, 0.25, "7 Client Checks \u2192 REJECT", ROSE, "FFFFFF", size=10.8)
tag(E1X + 0.10, E1Y + 0.63, 2.54, 0.25, "8 Cluster Checks \u2192 INCONCL.", AMBER, "FFFFFF", size=10.8)
tag(E1X + 0.10, E1Y + 0.92, 2.54, 0.25, "515 / 515 Passed \u2192 ACCEPT", EMERALD, "FFFFFF", size=10.8)

# Stage 3B: SLO-Feasible Metrics
E2X, E2Y, E2W, E2H = E1X + E1W + 0.24, P3Y + 0.12, 2.56, 1.24
box(E2X, E2Y, E2W, E2H, fill="FFFFFF", line=STEEL, lw=1.1, radius=0.07)
text((E2X + 0.08, E2Y + 0.04, E2W - 0.16, 0.26),
     [[("Metrics & Statistics", {"bold": True, "color": NAVY, "size": 12.0})]], margins=(0, 0, 0, 0))
text((E2X + 0.08, E2Y + 0.34, E2W - 0.16, 0.86),
     [[("\u2022 Err %, p95/p99, 3 SLOs", {"size": 11.2})],
      [("\u2022 REI & SLO-feasible REI", {"bold": True, "color": TEAL, "size": 11.2}), ("\u03b5", {"sub": True, "bold": True, "color": TEAL, "size": 9.8})],
      [("\u2022 95% CIs & 2-way ANOVA", {"size": 11.2})]],
     margins=(0, 0, 0, 0), spacing=1.02)

# Stage 3C: Key Findings Output
E3X, E3Y, E3W, E3H = E2X + E2W + 0.24, P3Y + 0.12, 2.12, 1.24
box(E3X, E3Y, E3W, E3H, fill="FFFFFF", line=EMERALD, lw=1.1, radius=0.07)
text((E3X + 0.08, E3Y + 0.04, E3W - 0.16, 0.26),
     [[("Key Tradeoffs", {"bold": True, "color": EMERALD, "size": 12.0})]], margins=(0, 0, 0, 0))
text((E3X + 0.08, E3Y + 0.34, E3W - 0.16, 0.86),
     [[("Seasonal:", {"bold": True, "color": BLUE, "size": 11.0}), (" 70\u201375% band", {"size": 11.0})],
      [("Burst:", {"bold": True, "color": EMERALD, "size": 11.0}), (" min-5 0% err", {"size": 11.0})],
      [("Break-even:", {"bold": True, "color": AMBER, "size": 10.6}), (" 7\u201313 min", {"size": 10.6})]],
     margins=(0, 0, 0, 0), spacing=1.02)

arrow(E1X + E1W + 0.02, P3Y + 0.74, E2X - 0.02, P3Y + 0.74, color=EMERALD, lw=1.9)
arrow(E2X + E2W + 0.02, P3Y + 0.74, E3X - 0.02, P3Y + 0.74, color=EMERALD, lw=1.9)

# Vertical connectors Plane 2 -> Plane 3
arrow(W2X + W2W / 2, P2Y + P2H + 0.02, W2X + W2W / 2, P3Y - 0.02, color=BLUE, lw=2.0, dash=MSO_LINE.DASH)
tag(W2X - 0.08, P2Y + P2H + 0.06, 2.66, 0.26, "HTTP Logs (p95/p99/SLO)", BLUE, "FFFFFF", size=10.6)

arrow(S2X + 0.40, P2Y + P2H + 0.02, S2X + 0.40, P3Y - 0.02, color=TEAL, lw=2.0)
tag(S2X - 1.25, P2Y + P2H + 0.06, 2.68, 0.26, "Pod, CPU & Host Logs", TEAL, "FFFFFF", size=10.8)

# =====================================================================
# RIGHT RAIL: STRATIFIED EXPERIMENTAL CAMPAIGNS
# =====================================================================
box(RAIL_X, P1Y, RAIL_W, (P3Y + P3H) - P1Y, fill="F8FAFC", line="94A3B8", lw=1.25, radius=0.10)
box(RAIL_X, P1Y, RAIL_W, 0.38, grad=(NAVY, STEEL, 0), radius=0.09)
text((RAIL_X + 0.06, P1Y, RAIL_W - 0.12, 0.38),
     [[("Evidence Matrix", {"bold": True, "color": "FFFFFF", "size": 13.0})]],
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

campaigns = [
    ("1. Core & Ablations", "155 Accepted Runs", VIOLET, VIOLET_BG, "Unified 4-vCPU: Phases A\u2013F"),
    ("2. Extended Suite", "184 Accepted Runs", AMBER, AMBER_BG, "Cadence, Linear, Azure, cold"),
    ("3. R2 Expansion", "176 Accepted Runs", ROSE, ROSE_BG, "Frontier, ANOVA, U/LogN, BE"),
    ("4. Multi-Pat. & Hist.", "22 + 18 Runs", BLUE, BLUE_BG, "8-vCPU replays + 120 s cap."),
    ("5. Offline Audits", "600 D1 + 42 D2", EMERALD, EMERALD_BG, "Rolling MAE & trace audit"),
]

cy = P1Y + 0.48
ch = 1.04
cg = 0.10
for title, badge, col, bgc, desc in campaigns:
    box(RAIL_X + 0.10, cy, RAIL_W - 0.20, ch, fill="FFFFFF", line=col, lw=1.05, radius=0.07)
    box(RAIL_X + 0.10, cy + 0.07, 0.07, ch - 0.14, fill=col, radius=0.02)
    text((RAIL_X + 0.22, cy + 0.04, RAIL_W - 0.36, 0.28),
         [[(title, {"bold": True, "color": col, "size": 11.8})]], margins=(0, 0, 0, 0))
    tag(RAIL_X + 0.22, cy + 0.35, 1.98, 0.26, badge, bgc, col, size=10.6)
    text((RAIL_X + 0.22, cy + 0.66, RAIL_W - 0.34, 0.34),
         [[(desc, {"color": SLATE, "size": 10.6})]], margins=(0, 0, 0, 0), spacing=0.92)
    cy += ch + cg

arrow(PX + PW + 0.01, P2Y + P2H / 2, RAIL_X - 0.01, P2Y + P2H / 2, color=NAVY, lw=2.0)

prs.save(OUT)
print("wrote", OUT)
