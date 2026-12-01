#!/usr/bin/env python3
"""Alternate Framework Diagram 1 (Editable PowerPoint -> PDF & PNG).

Two-panel IEEE Transactions systems-paper architecture:
  (a) Live Kubernetes Closed-Loop Benchmarking Architecture with real cloud widgets
      (trace cylinders, open-loop injector, K8s cluster boundary, NodePort router,
      3D pod fleet with CPU bars & 5s readiness heartbeat, metrics-server gauge,
      3-track controller switchboard, closed actuation loop, and 15-check gate).
  (b) At-a-Glance Mechanistic Discovery: Seasonal 50-80% Calibration Knee vs.
      Burst Cold-Start Readiness Lag & Cost-Error Pareto Frontier.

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
OUT = OUT_DIR / "fig_framework_alt1.pptx"

W, H = 12.0, 6.85
FONT = "Segoe UI"


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h.lstrip("#"))


NAVY = "0F2A4A"
BLUE = "1D4ED8"
BLUE_L = "DBEAFE"
BLUE_BG = "F0F6FF"
TEAL = "0D7377"
TEAL_L = "CCFBF1"
TEAL_BG = "F0FDFA"
INDIGO = "4F46E5"
INDIGO_L = "E0E7FF"
INDIGO_BG = "F5F7FF"
AMBER = "C2410C"
AMBER_L = "FFEDD5"
AMBER_BG = "FFF7ED"
EMERALD = "047857"
EMERALD_L = "D1FAE5"
EMERALD_BG = "ECFDF5"
ROSE = "BE123C"
ROSE_L = "FFE4E6"
SLATE = "334155"
MUTED = "64748B"
BORDER = "CBD5E1"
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


def box(x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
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


def text(target, paras, size=8.5, color=INK, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, margins=(0.04, 0.02, 0.04, 0.02), spacing=1.0):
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


def arrow(x1, y1, x2, y2, color=SLATE, lw=1.6, dash=None, both=False):
    c = S.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    if dash:
        c.line.dash_style = dash
    ln = c.line._get_or_add_ln()
    _end(ln, "tailEnd")
    if both:
        _end(ln, "headEnd")
    return c


def poly(pts, color, lw=1.3, closed=False, fill=None, arrow_end=False, dash=None):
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


def tag(x, y, w, h, label, bg, fg="FFFFFF", size=7.5, bold=True):
    b = box(x, y, w, h, fill=bg, radius=h / 2)
    text(b, [[(label, {"bold": bold, "color": fg, "size": size})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0.02, 0, 0.02, 0), spacing=0.9)
    return b


def draw_k8s_badge(cx, cy, r=0.14, fill=NAVY):
    pts = []
    for k in range(7):
        ang = -math.pi / 2 + 2 * math.pi * k / 7
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    poly(pts, fill, lw=1.0, closed=True, fill=fill)
    box(cx - r * 0.44, cy - r * 0.44, r * 0.88, r * 0.88, fill=None, line="FFFFFF", lw=1.1, shape=MSO_SHAPE.OVAL)
    for k in range(7):
        ang = -math.pi / 2 + 2 * math.pi * k / 7
        poly([(cx + r * 0.14 * math.cos(ang), cy + r * 0.14 * math.sin(ang)),
              (cx + r * 0.68 * math.cos(ang), cy + r * 0.68 * math.sin(ang))], "FFFFFF", lw=0.9)


# =====================================================================
# CLEAN EDITORIAL CANVAS
# =====================================================================
box(0, 0, W, H, fill="FFFFFF", shape=MSO_SHAPE.RECTANGLE)

# Top panel header bar (a)
tag(0.16, 0.09, 0.30, 0.25, "(a)", NAVY, "FFFFFF", size=9.5)
text((0.52, 0.07, 11.2, 0.28),
     [[("Cloud-Native Closed-Loop Kubernetes Evaluation Architecture", {"bold": True, "color": NAVY, "size": 11.5}),
       ("   (306 accepted randomized QoS runs + multi-pattern replays + 600 offline scenarios)", {"color": MUTED, "size": 8.6})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

# Main top band starts at Y = 0.72 so dedicated telemetry corridor sits cleanly at Y = 0.45
TOP_Y = 0.72
BAND_H = 3.60

# =====================================================================
# LEFT ZONE: WORKLOAD SOURCES & FROZEN OPEN-LOOP LOAD INJECTOR
# =====================================================================
LX, LY, LW, LH = 0.16, TOP_Y, 2.38, BAND_H
box(LX, LY, LW, LH, fill=BLUE_BG, line="93C5FD", lw=1.15, radius=0.10)
box(LX, LY, LW, 0.32, grad=(NAVY, BLUE, 0), radius=0.09)
text((LX + 0.08, LY, LW - 0.16, 0.32),
     [[("Workload & Open-Loop Injector", {"bold": True, "color": "FFFFFF", "size": 9.1})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

# Sub-card 1: 6 Synthetic Patterns
box(LX + 0.09, LY + 0.40, LW - 0.18, 1.22, fill="FFFFFF", line="BFDBFE", lw=0.9, radius=0.06)
text((LX + 0.15, LY + 0.42, LW - 0.30, 0.20),
     [[("D1 Taxonomy (600 Scenarios)", {"bold": True, "color": NAVY, "size": 8.4})]], margins=(0, 0, 0, 0))

sparks = [
    ("Seasonal", BLUE, lambda t: 0.5 + 0.42 * math.sin(t * 6.283 * 1.5)),
    ("Burst", ROSE, lambda t: 0.14 + (0.82 if 0.42 < t < 0.56 else 0.0)),
    ("On/Off", TEAL, lambda t: 0.14 + (0.72 if 0.25 < t < 0.72 else 0.0)),
    ("Growing", EMERALD, lambda t: 0.10 + 0.82 * t),
    ("Stepped", INDIGO, lambda t: 0.14 + 0.29 * min(2, int(t * 3))),
    ("Chaotic", AMBER, lambda t: 0.5 + 0.38 * math.sin(t * 35) * math.cos(t * 11)),
]
sw, sh = 0.62, 0.16
for idx, (nm, col, fn) in enumerate(sparks):
    r, c = divmod(idx, 3)
    ox = LX + 0.15 + c * (sw + 0.11)
    oy = LY + 0.79 + r * 0.43
    text((ox, oy - 0.16, sw + 0.05, 0.15), [[(nm, {"bold": True, "color": col, "size": 6.6})]], margins=(0, 0, 0, 0))
    box(ox - 0.01, oy - 0.01, sw + 0.02, sh + 0.02, fill="F8FAFC", line="E2E8F0", lw=0.5, radius=0.02)
    pts = [(ox + (j / 36) * sw, oy + sh - max(0.03, min(0.97, fn(j / 36))) * sh) for j in range(37)]
    if nm in ("Burst", "On/Off", "Stepped"):
        pts2 = [pts[0]]
        for p in pts[1:]:
            pts2.append((p[0], pts2[-1][1]))
            pts2.append(p)
        pts = pts2
    poly(pts, col, lw=1.25)

# Sub-card 2: Production Cloud Traces (cylinder icons)
box(LX + 0.09, LY + 1.69, LW - 0.18, 0.84, fill="FFFFFF", line="BFDBFE", lw=0.9, radius=0.06)
text((LX + 0.15, LY + 1.71, LW - 0.30, 0.20),
     [[("Production Cloud Traces", {"bold": True, "color": NAVY, "size": 8.4})]], margins=(0, 0, 0, 0))
traces = [("NASA '95", "HTTP", BLUE, BLUE_L), ("Alibaba '18", "CPU%", TEAL, TEAL_L), ("Azure '24", "LLM", INDIGO, INDIGO_L)]
for k, (t1, t2, lc, fc) in enumerate(traces):
    tx = LX + 0.16 + k * 0.70
    ty = LY + 1.93
    box(tx + 0.15, ty, 0.30, 0.31, fill=fc, line=lc, lw=0.9, shape=MSO_SHAPE.CAN)
    text((tx - 0.04, ty + 0.32, 0.68, 0.24),
         [[(t1, {"bold": True, "color": lc, "size": 6.6})], [(t2, {"color": MUTED, "size": 6.2})]],
         align=PP_ALIGN.CENTER, margins=(0, 0, 0, 0), spacing=0.85)

# Sub-card 3: Frozen Open-Loop aiohttp Dispatcher
box(LX + 0.09, LY + 2.60, LW - 0.18, 0.91, fill="FFFFFF", line=BLUE, lw=1.1, radius=0.06)
box(LX + 0.15, LY + 2.81, 0.25, 0.42, fill="FEF08A", line=AMBER, lw=0.9, shape=MSO_SHAPE.LIGHTNING_BOLT)
text((LX + 0.46, LY + 2.64, LW - 0.60, 0.84),
     [[("Open-Loop aiohttp Runner", {"bold": True, "color": BLUE, "size": 8.3})],
      [("Frozen trace.csv + SHA-256", {"size": 7.4})],
      [("120 s warmup \u2192 300 / 1,800 s", {"size": 7.4})],
      [("Guard: dispatch p99 \u2264 100 ms", {"bold": True, "color": ROSE, "size": 7.3})]],
     margins=(0, 0, 0, 0), spacing=0.96)

# =====================================================================
# CENTER ZONE: KUBERNETES CLUSTER SANDBOX (DATA PLANE + CONTROL SWITCHBOARD)
# =====================================================================
KX, KY, KW, KH = 2.96, TOP_Y, 6.28, BAND_H
box(KX, KY, KW, KH, fill="F8FAFC", line=TEAL, lw=1.4, radius=0.12, dash=MSO_LINE.DASH)
# Cluster header pill cleanly on top border
box(KX + 0.14, KY - 0.14, 4.24, 0.28, fill=TEAL, radius=0.14)
draw_k8s_badge(KX + 0.32, KY, r=0.12, fill=NAVY)
text((KX + 0.49, KY - 0.14, 3.84, 0.28),
     [[("Isolated Kubernetes Testbed (kind v1.32.2, Single-Arm Reset)", {"bold": True, "color": "FFFFFF", "size": 8.7})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
tag(KX + 4.46, KY - 0.12, 1.68, 0.24, "8 vCPU | 4 vCPU Exp. v2", "E2E8F0", SLATE, size=7.1)

# --- Data Plane Sub-Column ---
DX, DW = KX + 0.16, 2.44

# NodePort Ingress Service widget
box(DX, KY + 0.30, DW, 0.56, fill="FFFFFF", line=TEAL, lw=1.0, radius=0.07)
box(DX + 0.10, KY + 0.42, 0.34, 0.32, fill=TEAL_L, line=TEAL, lw=0.9, shape=MSO_SHAPE.HEXAGON)
text((DX + 0.10, KY + 0.42, 0.34, 0.32), [[("SVC", {"bold": True, "color": TEAL, "size": 6.5})]],
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((DX + 0.50, KY + 0.33, DW - 0.56, 0.50),
     [[("NodePort Service (30080 \u2192 18080)", {"bold": True, "color": TEAL, "size": 8.1})],
      [("Routes HTTP load across Ready pods", {"color": MUTED, "size": 7.2})]],
     margins=(0, 0, 0, 0), spacing=0.95)

# php-apache Pod Fleet widget
PY = KY + 1.04
box(DX, PY, DW, 1.46, fill=TEAL_BG, line=TEAL, lw=1.15, radius=0.08)
text((DX + 0.10, PY + 0.04, DW - 0.20, 0.22),
     [[("php-apache Deployment (1\u201320 Pods)", {"bold": True, "color": NAVY, "size": 8.3})]], margins=(0, 0, 0, 0))

pod_specs = [
    ("P1", "5EEAD4", TEAL, 0.72, TEAL),
    ("P2", "5EEAD4", TEAL, 0.78, TEAL),
    ("P3", "5EEAD4", TEAL, 0.86, ROSE),
    ("P4", "FDE68A", AMBER, 0.30, AMBER),
    ("..20", "E2E8F0", "94A3B8", 0.0, "94A3B8"),
]
for k, (lbl, fc, lc, util, bc) in enumerate(pod_specs):
    px = DX + 0.10 + k * 0.455
    py = PY + 0.29
    box(px, py, 0.36, 0.36, fill=fc, line=lc, lw=0.85, shape=MSO_SHAPE.CUBE)
    text((px - 0.02, py + 0.06, 0.34, 0.26), [[(lbl, {"bold": True, "color": INK, "size": 6.6})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    box(px, py + 0.40, 0.34, 0.08, fill="E2E8F0", line=None, radius=0.02)
    if util > 0:
        box(px, py + 0.40, 0.34 * util, 0.08, fill=bc, line=None, radius=0.02)

# Readiness probe heartbeat pulse bar
box(DX + 0.10, PY + 0.85, DW - 0.20, 0.53, fill="FFFFFF", line="99F6E4", lw=0.8, radius=0.05)
hx, hy = DX + 0.15, PY + 1.11
poly([(hx, hy), (hx + 0.10, hy), (hx + 0.15, hy - 0.11), (hx + 0.20, hy + 0.09),
      (hx + 0.25, hy - 0.05), (hx + 0.30, hy), (hx + 0.39, hy)], ROSE, lw=1.3)
text((DX + 0.58, PY + 0.88, DW - 0.72, 0.47),
     [[("200m req / 500m lim CPU", {"bold": True, "color": INK, "size": 7.5})],
      [("5 s readiness probe delay", {"bold": True, "color": ROSE, "size": 7.4})],
      [("5\u00d710\u2075 sqrt PHP load / req", {"color": MUTED, "size": 7.1})]],
     margins=(0, 0, 0, 0), spacing=0.90)

# metrics-server telemetry widget
MY = KY + 2.68
box(DX, MY, DW, 0.76, fill="FFFFFF", line=TEAL, lw=1.0, radius=0.07)
box(DX + 0.12, MY + 0.17, 0.42, 0.42, fill=TEAL_L, line=TEAL, lw=1.0, shape=MSO_SHAPE.OVAL)
arrow(DX + 0.33, MY + 0.38, DX + 0.48, MY + 0.24, color=ROSE, lw=1.3)
text((DX + 0.62, MY + 0.08, DW - 0.70, 0.62),
     [[("metrics-server v0.7.1", {"bold": True, "color": TEAL, "size": 8.3})],
      [("15 s CPU scrape window", {"size": 7.4})],
      [("5 s host load1 / mem / PSI", {"color": MUTED, "size": 7.2})]],
     margins=(0, 0, 0, 0), spacing=0.95)

arrow(DX + DW / 2, KY + 0.86, DX + DW / 2, PY - 0.02, color=TEAL, lw=1.5)
arrow(DX + DW / 2, PY + 1.46, DX + DW / 2, MY - 0.02, color=TEAL, lw=1.5)

# --- Controller Switchboard Sub-Column (wider 0.54" gap between Data Plane & Switchboard!) ---
CX, CW = KX + 3.14, 2.98
box(CX, KY + 0.28, CW, 3.16, fill="FFFFFF", line=INDIGO, lw=1.15, radius=0.09)
box(CX, KY + 0.28, CW, 0.28, grad=(INDIGO, "6366F1", 0), radius=0.08)
text((CX + 0.08, KY + 0.28, CW - 0.16, 0.28),
     [[("Controller Switchboard (18 Manifests, 1 Active)", {"bold": True, "color": "FFFFFF", "size": 8.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

# Track A: Reactive HPA
box(CX + 0.09, KY + 0.64, CW - 0.18, 1.04, fill=INDIGO_BG, line="A5B4FC", lw=0.9, radius=0.06)
box(CX + 0.09, KY + 0.70, 0.06, 0.92, fill=INDIGO, radius=0.02)
text((CX + 0.21, KY + 0.66, CW - 0.34, 0.98),
     [[("A. Reactive HPA (autoscaling/v2, 15 s)", {"bold": True, "color": INDIGO, "size": 8.1})],
      [("R", {"italic": True, "bold": True, "color": SLATE, "size": 7.3}), ("des", {"sub": True, "bold": True, "color": SLATE, "size": 6.5}),
       (" = clip(\u2308R", {"bold": True, "color": SLATE, "size": 7.2}), ("cur", {"sub": True, "bold": True, "color": SLATE, "size": 6.3}),
       ("\u00b7U", {"bold": True, "color": SLATE, "size": 7.2}), ("cur", {"sub": True, "bold": True, "color": SLATE, "size": 6.3}),
       ("/U", {"bold": True, "color": SLATE, "size": 7.2}), ("tgt", {"sub": True, "bold": True, "color": SLATE, "size": 6.3}),
       ("\u2309, R", {"bold": True, "color": SLATE, "size": 7.2}), ("min", {"sub": True, "bold": True, "color": SLATE, "size": 6.3}),
       (", 20) | 10% band", {"bold": True, "color": SLATE, "size": 7.1})],
      [("\u2022 Soft (50%/60 s) vs. Tuned (70%/300 s/+4)", {"size": 7.4})],
      [("\u2022 60/80% sweep \u2022 1-factor \u2022 Floor R", {"size": 7.3}), ("min", {"sub": True, "size": 6.4}), ("\u2208{5,7}", {"size": 7.3})]],
     margins=(0, 0, 0, 0), spacing=0.98)

# Track B: Predictive PHPA (forecast icon cleanly in bottom-right corner!)
box(CX + 0.09, KY + 1.75, CW - 0.18, 1.04, fill=AMBER_BG, line="FDBA74", lw=0.9, radius=0.06)
box(CX + 0.09, KY + 1.81, 0.06, 0.92, fill=AMBER, radius=0.02)
text((CX + 0.21, KY + 1.77, CW - 0.34, 0.98),
     [[("B. Predictive PHPA (jthomperoo v0.13.2)", {"bold": True, "color": AMBER, "size": 8.1})],
      [("\u0177", {"italic": True, "bold": True, "color": SLATE, "size": 7.4}), ("t+1", {"sub": True, "bold": True, "color": SLATE, "size": 6.4}),
       (" = \u2113", {"bold": True, "color": SLATE, "size": 7.3}), ("t", {"sub": True, "bold": True, "color": SLATE, "size": 6.4}),
       (" + b", {"bold": True, "color": SLATE, "size": 7.3}), ("t", {"sub": True, "bold": True, "color": SLATE, "size": 6.4}),
       (" + s", {"bold": True, "color": SLATE, "size": 7.3}), ("t+1\u2212m", {"sub": True, "bold": True, "color": SLATE, "size": 6.4}),
       ("   (10 s & 15 s sync)", {"bold": True, "color": SLATE, "size": 7.2})],
      [("\u2022 Holt\u2013Winters: 50%/70%, m\u2208{6,8}", {"size": 7.4})],
      [("\u2022 Linear PHPA: 50%/70% (20 s)", {"size": 7.4})]],
     margins=(0, 0, 0, 0), spacing=0.98)
# Clean mini forecast curve in open bottom-right of Track B
fx, fy = CX + CW - 0.68, KY + 2.66
poly([(fx, fy), (fx + 0.12, fy - 0.08), (fx + 0.22, fy - 0.03), (fx + 0.34, fy - 0.16)], AMBER, lw=1.35)
poly([(fx + 0.34, fy - 0.16), (fx + 0.50, fy - 0.26)], ROSE, lw=1.35, dash=MSO_LINE.DASH)
box(fx + 0.47, fy - 0.29, 0.06, 0.06, fill=ROSE, shape=MSO_SHAPE.OVAL)

# Track C: Oracle Static Control
box(CX + 0.09, KY + 2.86, CW - 0.18, 0.50, fill="F1F5F9", line="94A3B8", lw=0.9, radius=0.06)
box(CX + 0.09, KY + 2.91, 0.06, 0.40, fill=SLATE, radius=0.02)
text((CX + 0.21, KY + 2.89, CW - 0.34, 0.44),
     [[("C. Retrospective Oracle Control", {"bold": True, "color": SLATE, "size": 8.0})],
      [("Fixed static pool: 6 pods (seas.) / 8 pods (burst)", {"size": 7.3})]],
     margins=(0, 0, 0, 0), spacing=0.95)

# Closed-loop arrows cleanly centered in the 0.54" gap!
gap_mid = (DX + DW + CX) / 2
# 1. CPU metrics: metrics-server -> Controller Switchboard
poly([(DX + DW + 0.02, MY + 0.38), (gap_mid, MY + 0.38),
      (gap_mid, KY + 2.26), (CX - 0.02, KY + 2.26)], TEAL, lw=1.6, arrow_end=True)
tag(gap_mid - 0.23, KY + 2.50, 0.46, 0.22, "CPU%", TEAL, "FFFFFF", size=6.7)

# 2. Replica Actuation: Controller Switchboard -> php-apache Pod Fleet
poly([(CX - 0.02, KY + 1.24), (DX + DW + 0.02, KY + 1.24)], INDIGO, lw=1.8, dash=MSO_LINE.DASH, arrow_end=True)
text((DX + DW + 0.02, KY + 0.88, CX - (DX + DW) - 0.04, 0.34),
     [[("Scale", {"bold": True, "color": INDIGO, "size": 6.9})],
      [("R", {"italic": True, "bold": True, "color": INDIGO, "size": 6.9}), ("des", {"sub": True, "bold": True, "color": INDIGO, "size": 5.8})]],
     align=PP_ALIGN.CENTER, margins=(0, 0, 0, 0), spacing=0.85)

# =====================================================================
# RIGHT ZONE: 15-CHECK INTEGRITY GATE & MULTI-METRIC EVALUATOR
# =====================================================================
RX, RY, RW, RH = 9.58, TOP_Y, 2.26, BAND_H
box(RX, RY, RW, RH, fill=EMERALD_BG, line="6EE7B7", lw=1.15, radius=0.10)
box(RX, RY, RW, 0.32, grad=(EMERALD, "10B981", 0), radius=0.09)
text((RX + 0.08, RY, RW - 0.16, 0.32),
     [[("Integrity Gate & Metrics", {"bold": True, "color": "FFFFFF", "size": 9.1})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

box(RX + 0.10, RY + 0.40, RW - 0.20, 1.34, fill="FFFFFF", line="A7F3D0", lw=0.9, radius=0.06)
text((RX + 0.16, RY + 0.42, RW - 0.32, 0.20),
     [[("15-Check Validator", {"bold": True, "color": EMERALD, "size": 8.4})]], margins=(0, 0, 0, 0))
dia = box(RX + 0.16, RY + 0.66, 0.46, 0.46, fill=EMERALD_L, line=EMERALD, lw=1.0, shape=MSO_SHAPE.DIAMOND)
text(dia, [[("15?", {"bold": True, "color": EMERALD, "size": 7.5})]],
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
tag(RX + 0.68, RY + 0.65, 1.38, 0.19, "7 client \u2192 REJECT", ROSE, "FFFFFF", size=6.7)
tag(RX + 0.68, RY + 0.88, 1.38, 0.19, "8 cluster \u2192 INCONCL.", AMBER, "FFFFFF", size=6.7)
tag(RX + 0.68, RY + 1.11, 1.38, 0.19, "306/306 \u2192 ACCEPT", EMERALD, "FFFFFF", size=6.7)
text((RX + 0.16, RY + 1.36, RW - 0.32, 0.34),
     [[("Zero telemetry imputation;\nfailed runs kept archived", {"color": MUTED, "size": 7.0})]],
     margins=(0, 0, 0, 0), spacing=0.90)

box(RX + 0.10, RY + 1.82, RW - 0.20, 1.68, fill="FFFFFF", line="A7F3D0", lw=0.9, radius=0.06)
text((RX + 0.16, RY + 1.86, RW - 0.32, 1.60),
     [[("QoS, Cost & Efficiency", {"bold": True, "color": NAVY, "size": 8.4})],
      [("\u2022 HTTP error %, p95, SLO>0.5 s", {"size": 7.4})],
      [("\u2022 Ready pod-s & hot fraction", {"size": 7.4})],
      [("\u2022 REI = (1 \u2212 E) / \u03bc", {"bold": True, "color": TEAL, "size": 7.5}), ("ready", {"sub": True, "bold": True, "color": TEAL, "size": 6.4})],
      [("\u2022 REI", {"bold": True, "color": EMERALD, "size": 7.5}), ("\u03b5", {"sub": True, "bold": True, "color": EMERALD, "size": 6.6}),
       (": feasible iff E \u2264 \u03b5", {"bold": True, "color": EMERALD, "size": 7.5})],
      [("\u2022 5,000-boot 95% CIs & d", {"size": 7.4})],
      [("\u2022 Cost\u2013Error Pareto frontier", {"size": 7.4})]],
     margins=(0, 0, 0, 0), spacing=1.02)

# Inter-zone arrows
arrow(LX + LW + 0.02, KY + 0.58, DX - 0.02, KY + 0.58, color=BLUE, lw=1.8)
text((LX + LW + 0.01, KY + 0.26, 0.44, 0.30), [[("HTTP\nLoad", {"bold": True, "color": BLUE, "size": 7.0})]],
     align=PP_ALIGN.CENTER, margins=(0, 0, 0, 0), spacing=0.85)

arrow(KX + KW + 0.02, KY + 1.82, RX - 0.02, KY + 1.82, color=EMERALD, lw=1.8)
text((KX + KW - 0.02, KY + 1.44, 0.38, 0.34), [[("Scale\nLogs", {"bold": True, "color": EMERALD, "size": 6.8})]],
     align=PP_ALIGN.CENTER, margins=(0, 0, 0, 0), spacing=0.85)

# Clean dedicated Client Telemetry corridor at Y = 0.46 (zero overlap!)
poly([(LX + LW / 2, LY - 0.01), (LX + LW / 2, 0.46), (RX + RW / 2, 0.46), (RX + RW / 2, RY - 0.02)],
     BLUE, lw=1.4, dash=MSO_LINE.DASH, arrow_end=True)
tag(4.78, 0.36, 2.75, 0.20, "Per-request HTTP logs (status, p95 latency, dispatch delay)", BLUE, "FFFFFF", size=6.8)

# =====================================================================
# BOTTOM HALF (b): MECHANISTIC OUTCOME VISUALIZATION
# =====================================================================
BY = 4.46
tag(0.16, BY, 0.30, 0.25, "(b)", NAVY, "FFFFFF", size=9.5)
text((0.52, BY - 0.02, 11.2, 0.28),
     [[("Mechanistic Finding at a Glance: Why Baseline Calibration & Readiness Lag Flip Controller Rankings", {"bold": True, "color": NAVY, "size": 10.6})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

# --- Panel B1 (Left): Seasonal Calibration Knee ---
B1X, B1Y, B1W, B1H = 0.16, 4.78, 5.72, 1.96
box(B1X, B1Y, B1W, B1H, fill="F8FAFC", line=BORDER, lw=1.0, radius=0.09)
text((B1X + 0.12, B1Y + 0.06, B1W - 0.24, 0.22),
     [[("1. Serviceable Seasonal Load (0.00% Errors): One Reactive Knob Flips the Ranking", {"bold": True, "color": BLUE, "size": 8.6})]],
     margins=(0, 0, 0, 0))

bars = [
    ("HW orig. (50%)", 1625, 0.081, "0.187", ROSE),
    ("HW retuned (70%)", 1362, 0.081, "0.223", AMBER),
    ("Soft HPA (50%)", 1221, 0.087, "0.246", BLUE),
    ("Tuned HPA (70%)", 909, 0.281, "0.330*", EMERALD),
    ("HPA 80% (hot!)", 857, 0.572, "0.351", "7C3AED"),
]
bx0 = B1X + 1.26
max_w = 2.40
for i, (lbl, pods, hot, rei, col) in enumerate(bars):
    by = B1Y + 0.36 + i * 0.30
    text((B1X + 0.08, by - 0.01, 1.14, 0.22), [[(lbl, {"bold": (i == 3), "color": EMERALD if i == 3 else INK, "size": 7.5})]],
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    bw = (pods / 1700.0) * max_w
    box(bx0, by + 0.02, bw, 0.19, fill=col, radius=0.03)
    text((bx0 + bw + 0.06, by - 0.01, 1.95, 0.22),
         [[(f"{pods} pod-s | REI {rei} (hot {hot:.2f})", {"bold": (i in (3, 4)), "color": ROSE if i == 4 else SLATE, "size": 6.9})]],
         anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

# Knee callout neatly in open bottom-right below the longer top bars!
tag(B1X + 4.44, B1Y + 1.25, 1.18, 0.54, "70% = knee\n(80% doubles\nhot CPU)", EMERALD_L, EMERALD, size=6.5)

# --- Panel B2 (Right): Burst Cold-Start Lag & Cost-Error Pareto Frontier ---
B2X, B2Y, B2W, B2H = 6.04, 4.78, 5.80, 1.96
box(B2X, B2Y, B2W, B2H, fill="F8FAFC", line=BORDER, lw=1.0, radius=0.09)
text((B2X + 0.12, B2Y + 0.06, B2W - 0.24, 0.22),
     [[("2. Burst Overload (300 s): Cold-Start Readiness Lag vs. Matched-Floor Pareto Frontier", {"bold": True, "color": ROSE, "size": 8.6})]],
     margins=(0, 0, 0, 0))

px0, py0, pw, ph = B2X + 0.54, B2Y + 1.54, 2.76, 1.08
arrow(px0, py0, px0 + pw + 0.12, py0, color=SLATE, lw=1.1)
arrow(px0, py0, px0, py0 - ph - 0.08, color=SLATE, lw=1.1)
text((px0 + pw - 0.85, py0 + 0.12, 1.00, 0.18), [[("Pod-seconds \u2192", {"size": 6.8, "color": MUTED, "bold": True})]],
     align=PP_ALIGN.RIGHT, margins=(0, 0, 0, 0))
text((B2X + 0.04, py0 - ph - 0.08, 0.48, 0.22), [[("Err %", {"size": 6.8, "color": MUTED, "bold": True})]],
     align=PP_ALIGN.RIGHT, margins=(0, 0, 0, 0))

sy15 = py0 - (15.0 / 55.0) * ph
poly([(px0, sy15), (px0 + pw, sy15)], ROSE, lw=0.9, dash=MSO_LINE.DASH)
text((px0 + 0.04, sy15 - 0.16, 1.15, 0.14), [[("\u03b5 = 15% SLO budget", {"size": 6.2, "color": ROSE, "bold": True})]], margins=(0, 0, 0, 0))

def pt(pods, err):
    return (px0 + ((pods - 450) / 2100.0) * pw, py0 - (err / 55.0) * ph)

poly([pt(591, 47.5), pt(906, 26.1), pt(1500, 0.0)], "94A3B8", lw=1.2)

pts_data = [
    (591, 47.5, "Tuned 70% (infeas.)", BLUE, 0.07, -0.09),
    (906, 26.1, "Soft 50%", INDIGO, 0.07, -0.09),
    (1403, 17.9, "HW ret.", AMBER, -0.10, -0.19),
    (1500, 0.0, "HPA min5 (0%, REI 0.20)", EMERALD, -0.22, -0.21),
    (2133, 0.0, "Linear 70%", TEAL, -0.58, 0.04),
    (2222, 12.4, "HW orig.", ROSE, -0.18, -0.21),
]
for pods, err, lbl, col, dx, dy in pts_data:
    cx, cy = pt(pods, err)
    r = 0.055 if "min5" in lbl else 0.042
    box(cx - r, cy - r, 2 * r, 2 * r, fill=col, line="FFFFFF", lw=0.6, shape=MSO_SHAPE.OVAL)
    text((cx + dx, cy + dy, 1.38, 0.16), [[(lbl, {"bold": ("min5" in lbl), "color": col, "size": 6.4})]],
         margins=(0, 0, 0, 0))

box(B2X + 3.54, B2Y + 0.36, 2.14, 1.48, fill="FFFFFF", line="FECDD3", lw=0.9, radius=0.06)
text((B2X + 3.62, B2Y + 0.40, 1.98, 1.40),
     [[("Key Tradeoff Boundary", {"bold": True, "color": NAVY, "size": 8.0})],
      [("\u2022 R", {"size": 7.1}), ("min", {"sub": True, "size": 6.2}), ("=1 HPA drops 47.5% on\n   burst (5 s+ readiness lag).", {"size": 7.1})],
      [("\u2022 HPA min5 hits 0.00% burst\n   errors at 29.7% lower cost\n   than Linear 70%.", {"bold": True, "color": EMERALD, "size": 7.1})],
      [("\u2022 30 min composite exposes\n   the tax: +50.1% valley cost.", {"color": AMBER, "bold": True, "size": 7.1})]],
     margins=(0, 0, 0, 0), spacing=0.94)

prs.save(OUT)
print("wrote", OUT)
