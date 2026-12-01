#!/usr/bin/env python3
"""Alternate Framework Diagram 2 (Editable PowerPoint -> PDF & PNG).

Classic IEEE TSC / ACM SOSP Horizontal 3-Plane Cloud-Native Architecture Blueprint:
  - Plane 1 (Top):    Kubernetes Control & Forecasting Plane (Reactive HPA | Predictive PHPA | Oracle Static)
  - Plane 2 (Middle): Live Cluster Execution & Workload Data Plane (Traces -> aiohttp -> NodePort -> php-apache -> metrics-server)
                      connected to Plane 1 by a true vertical closed control loop (CPU% up, R_des actuation down)
  - Plane 3 (Bottom): Automated 15-Check Integrity Gate & SLO-Feasible Evaluation Engine (Equations + Pareto)
  - Right Rail:       Stratified Experimental Evidence Matrix (all 5 campaigns, 306+ live runs + 600 offline scenarios)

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

W, H = 12.2, 6.75
FONT = "Segoe UI"


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h.lstrip("#"))


# Refined jewel-tone cloud-blueprint palette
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
MUTED = "64748B"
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


def text(target, paras, size=8.3, color=INK, align=PP_ALIGN.LEFT,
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


def tag(x, y, w, h, label, bg, fg="FFFFFF", size=7.2, bold=True):
    b = box(x, y, w, h, fill=bg, radius=h / 2)
    text(b, [[(label, {"bold": bold, "color": fg, "size": size})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0.02, 0, 0.02, 0), spacing=0.9)
    return b


def draw_k8s_wheel(cx, cy, r=0.14, fill=BLUE):
    pts = [(cx + r * math.cos(-math.pi / 2 + 2 * math.pi * k / 7),
            cy + r * math.sin(-math.pi / 2 + 2 * math.pi * k / 7)) for k in range(7)]
    poly(pts, fill, lw=1.0, closed=True, fill=fill)
    box(cx - r * 0.44, cy - r * 0.44, r * 0.88, r * 0.88, fill=None, line="FFFFFF", lw=1.1, shape=MSO_SHAPE.OVAL)
    for k in range(7):
        a = -math.pi / 2 + 2 * math.pi * k / 7
        poly([(cx + r * 0.14 * math.cos(a), cy + r * 0.14 * math.sin(a)),
              (cx + r * 0.68 * math.cos(a), cy + r * 0.68 * math.sin(a))], "FFFFFF", lw=0.85)


# =====================================================================
# WHITE EDITORIAL CANVAS + TOP TITLE RIBBON
# =====================================================================
box(0, 0, W, H, fill="FFFFFF", shape=MSO_SHAPE.RECTANGLE)

# Subtle editorial top rule + title
box(0.16, 0.10, W - 0.32, 0.40, grad=(NAVY, STEEL, 0), radius=0.07)
draw_k8s_wheel(0.42, 0.30, r=0.13, fill="38BDF8")
text((0.62, 0.10, 8.6, 0.40),
     [[("Calibrated Kubernetes Autoscaling Benchmark  \u2014  Three-Plane Cloud Architecture", {"bold": True, "color": "FFFFFF", "size": 11.2})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
tag(9.42, 0.18, 2.50, 0.24, "Open Artifacts | 18 Policies | 339+ Runs", "1E40AF", "E0F2FE", size=7.4)

# Left 3-plane blueprint coordinates
PX = 0.16
PW = 8.96
RAIL_X = 9.28
RAIL_W = W - RAIL_X - 0.16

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
    r.font.size = Pt(8.0)
    r.font.bold = True
    r.font.color.rgb = rgb("FFFFFF")


# =====================================================================
# PLANE 1 (TOP): CONTROL & FORECASTING PLANE
# =====================================================================
P1Y, P1H = 0.62, 1.84
box(PX, P1Y, PW, P1H, fill=VIOLET_BG, line=VIOLET_BD, lw=1.25, radius=0.10)
vertical_spine(PX, P1Y, 0.34, P1H, "CONTROL PLANE", VIOLET)

# Plane 1 header line
text((PX + 0.44, P1Y + 0.04, 8.40, 0.22),
     [[("Single-Arm Autoscaling Control Plane", {"bold": True, "color": VIOLET, "size": 9.2}),
       ("   (1 active policy per run; operator pod restarted before every predictive trial)", {"color": MUTED, "size": 7.4})]],
     margins=(0, 0, 0, 0))

# Module 1A: Reactive HPA
M1X, M1Y, M1W, M1H = PX + 0.44, P1Y + 0.30, 3.12, 1.44
box(M1X, M1Y, M1W, M1H, fill="FFFFFF", line=BLUE, lw=1.1, radius=0.07)
box(M1X, M1Y, M1W, 0.26, fill=BLUE, radius=0.06)
text((M1X + 0.08, M1Y, M1W - 0.16, 0.26),
     [[("Reactive HPA  (autoscaling/v2, 15 s loop)", {"bold": True, "color": "FFFFFF", "size": 8.0})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((M1X + 0.08, M1Y + 0.30, M1W - 0.16, 0.72),
     [[("R", {"italic": True, "bold": True, "color": NAVY, "size": 7.8}), ("des", {"sub": True, "bold": True, "color": NAVY, "size": 6.4}),
       (" = clip(\u2308R", {"bold": True, "color": NAVY, "size": 7.6}), ("cur", {"sub": True, "bold": True, "color": NAVY, "size": 6.4}),
       ("\u00b7U", {"bold": True, "color": NAVY, "size": 7.6}), ("cur", {"sub": True, "bold": True, "color": NAVY, "size": 6.4}),
       ("/U", {"bold": True, "color": NAVY, "size": 7.6}), ("tgt", {"sub": True, "bold": True, "color": NAVY, "size": 6.4}),
       ("\u2309, R", {"bold": True, "color": NAVY, "size": 7.6}), ("min", {"sub": True, "bold": True, "color": NAVY, "size": 6.4}),
       (", 20)  [10% band]", {"bold": True, "color": NAVY, "size": 7.3})],
      [("\u2022 Soft: 50% / 60 s down   \u2022 Tuned: 70% / 300 s / +4", {"size": 7.3})],
      [("\u2022 1-factor ablations: target70, down300, bound-up", {"size": 7.3})]],
     margins=(0, 0, 0, 0), spacing=1.02)
# Mini badges along bottom of Reactive HPA
tag(M1X + 0.08, M1Y + 1.15, 0.94, 0.21, "50\u201380% Sweep", BLUE_BG, BLUE, size=6.7)
tag(M1X + 1.07, M1Y + 1.15, 0.96, 0.21, "Matched R_min 5/7", EMERALD_BG, EMERALD, size=6.6)
tag(M1X + 2.08, M1Y + 1.15, 0.96, 0.21, "9 YAML Policies", "F1F5F9", SLATE, size=6.7)

# Module 1B: Predictive PHPA
M2X, M2Y, M2W, M2H = M1X + M1W + 0.14, P1Y + 0.30, 3.36, 1.44
box(M2X, M2Y, M2W, M2H, fill="FFFFFF", line=AMBER, lw=1.1, radius=0.07)
box(M2X, M2Y, M2W, 0.26, fill=AMBER, radius=0.06)
text((M2X + 0.08, M2Y, M2W - 0.16, 0.26),
     [[("Predictive PHPA  (jthomperoo v0.13.2)", {"bold": True, "color": "FFFFFF", "size": 8.0})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((M2X + 0.08, M2Y + 0.30, M2W - 0.72, 0.80),
     [[("\u0177", {"italic": True, "bold": True, "color": NAVY, "size": 7.8}), ("t+1", {"sub": True, "bold": True, "color": NAVY, "size": 6.4}),
       (" = \u2113", {"bold": True, "color": NAVY, "size": 7.6}), ("t", {"sub": True, "bold": True, "color": NAVY, "size": 6.4}),
       (" + b", {"bold": True, "color": NAVY, "size": 7.6}), ("t", {"sub": True, "bold": True, "color": NAVY, "size": 6.4}),
       (" + s", {"bold": True, "color": NAVY, "size": 7.6}), ("t+1\u2212m", {"sub": True, "bold": True, "color": NAVY, "size": 6.4}),
       ("  (\u03b1=.9, \u03b2=.2, \u03b3=.3)", {"color": SLATE, "size": 7.1})],
      [("\u2022 HW orig. (50%, m=6) vs. retuned (70%, m=8)", {"size": 7.3})],
      [("\u2022 Cadence control: 10 s vs. 15 s syncPeriod", {"size": 7.3})],
      [("\u2022 Linear PHPA (50%/70%, 20 s lookahead)", {"size": 7.3})]],
     margins=(0, 0, 0, 0), spacing=0.98)
# Mini forecast curve on right inside M2
fx, fy = M2X + M2W - 0.64, M2Y + 0.96
box(fx - 0.04, M2Y + 0.36, 0.62, 0.68, fill=AMBER_BG, line=AMBER_BD, lw=0.7, radius=0.04)
poly([(fx, fy - 0.08), (fx + 0.12, fy - 0.24), (fx + 0.22, fy - 0.16), (fx + 0.34, fy - 0.36)], AMBER, lw=1.35)
poly([(fx + 0.34, fy - 0.36), (fx + 0.50, fy - 0.52)], ROSE, lw=1.35, dash=MSO_LINE.DASH)
box(fx + 0.47, fy - 0.55, 0.06, 0.06, fill=ROSE, shape=MSO_SHAPE.OVAL)
tag(M2X + 0.08, M2Y + 1.15, 1.04, 0.21, "HW 50%/70% m=6,8", AMBER_BG, AMBER, size=6.6)
tag(M2X + 1.17, M2Y + 1.15, 1.02, 0.21, "15 s Cadence Arm", ROSE_BG, ROSE, size=6.6)
tag(M2X + 2.24, M2Y + 1.15, 1.04, 0.21, "Linear 50%/70%", BLUE_BG, BLUE, size=6.6)

# Module 1C: Oracle Static & Reset Guard
M3X, M3Y, M3W, M3H = M2X + M2W + 0.14, P1Y + 0.30, 1.76, 1.44
box(M3X, M3Y, M3W, M3H, fill="FFFFFF", line=SLATE, lw=1.0, radius=0.07)
box(M3X, M3Y, M3W, 0.26, fill=SLATE, radius=0.06)
text((M3X + 0.06, M3Y, M3W - 0.12, 0.26),
     [[("Oracle Static Control", {"bold": True, "color": "FFFFFF", "size": 7.8})]],
     anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((M3X + 0.08, M3Y + 0.32, M3W - 0.16, 1.08),
     [[("Retrospective Sizing", {"bold": True, "color": NAVY, "size": 7.6})],
      [("Fixed R = \u2308\u03bc", {"size": 7.3}), ("ready", {"sub": True, "size": 6.2}), ("(HW)\u2309", {"size": 7.3})],
      [("\u2022 6 pods (seasonal)", {"size": 7.2})],
      [("\u2022 8 pods (burst)", {"size": 7.2})],
      [("Isolates cold-start\nreadiness probe lag", {"italic": True, "color": ROSE, "size": 7.0})]],
     margins=(0, 0, 0, 0), spacing=0.96)

# =====================================================================
# PLANE 2 (MIDDLE): DATA & EXECUTION PLANE (LIVE KUBERNETES CLUSTER)
# =====================================================================
P2Y, P2H = 2.86, 1.94
box(PX, P2Y, PW, P2H, fill=TEAL_BG, line=TEAL_BD, lw=1.3, radius=0.10)
vertical_spine(PX, P2Y, 0.34, P2H, "DATA & CLUSTER PLANE", TEAL)

text((PX + 0.44, P2Y + 0.04, 8.3, 0.22),
     [[("Open-Loop Load Injection & Isolated Single-Node Kubernetes Execution", {"bold": True, "color": TEAL, "size": 9.2}),
       ("   (kind v1.32.2 on 8-vCPU host & 4-vCPU Exp. v2 VM; Docker Desktop Prot. A)", {"color": MUTED, "size": 7.3})]],
     margins=(0, 0, 0, 0))

# Module 2A: Workload Store + Mini Sparklines
W2X, W2Y, W2W, W2H = PX + 0.44, P2Y + 0.30, 2.08, 1.54
box(W2X, W2Y, W2W, W2H, fill="FFFFFF", line=BLUE_BD, lw=1.0, radius=0.07)
text((W2X + 0.08, W2Y + 0.04, W2W - 0.16, 0.20),
     [[("Workloads & Cloud Traces", {"bold": True, "color": BLUE, "size": 8.0})]], margins=(0, 0, 0, 0))
# 6 mini sparklines (3x2)
sparks2 = [
    ("Seas.", BLUE, lambda t: 0.5 + 0.42 * math.sin(t * 6.283 * 1.5)),
    ("Burst", ROSE, lambda t: 0.14 + (0.82 if 0.42 < t < 0.56 else 0.0)),
    ("On/Off", TEAL, lambda t: 0.14 + (0.72 if 0.25 < t < 0.72 else 0.0)),
    ("Grow", EMERALD, lambda t: 0.10 + 0.82 * t),
    ("Step", VIOLET, lambda t: 0.14 + 0.29 * min(2, int(t * 3))),
    ("Chaos", AMBER, lambda t: 0.5 + 0.38 * math.sin(t * 35) * math.cos(t * 11)),
]
sw2, sh2 = 0.55, 0.15
for k, (nm, col, fn) in enumerate(sparks2):
    r, c = divmod(k, 3)
    ox = W2X + 0.09 + c * (sw2 + 0.11)
    oy = W2Y + 0.40 + r * 0.36
    text((ox, oy - 0.14, sw2 + 0.05, 0.13), [[(nm, {"bold": True, "color": col, "size": 6.2})]], margins=(0, 0, 0, 0))
    pts = [(ox + (j / 30) * sw2, oy + sh2 - max(0.04, min(0.96, fn(j / 30))) * sh2) for j in range(31)]
    if nm in ("Burst", "On/Off", "Step"):
        p2 = [pts[0]]
        for p in pts[1:]:
            p2.append((p[0], p2[-1][1]))
            p2.append(p)
        pts = p2
    poly(pts, col, lw=1.15)
# Trace cylinders row at bottom of W2
box(W2X + 0.08, W2Y + 0.98, W2W - 0.16, 0.48, fill=BLUE_BG, line=BLUE_BD, lw=0.7, radius=0.05)
text((W2X + 0.12, W2Y + 1.00, W2W - 0.24, 0.44),
     [[("Real Traces + Composite:", {"bold": True, "color": NAVY, "size": 7.1})],
      [("NASA '95 | Alibaba '18 | Azure '24 LLM", {"color": BLUE, "bold": True, "size": 6.8})],
      [("30 min multi-regime mix (10\u201385 RPS)", {"color": MUTED, "size": 6.6})]],
     margins=(0, 0, 0, 0), spacing=0.92)

# Module 2B: Open-Loop aiohttp Injector
I2X, I2Y, I2W, I2H = W2X + W2W + 0.24, P2Y + 0.30, 1.50, 1.54
box(I2X, I2Y, I2W, I2H, fill="FFFFFF", line=BLUE, lw=1.05, radius=0.07)
box(I2X + 0.10, I2Y + 0.10, 0.22, 0.32, fill="FEF08A", line=AMBER, lw=0.8, shape=MSO_SHAPE.LIGHTNING_BOLT)
text((I2X + 0.36, I2Y + 0.06, I2W - 0.42, 0.38),
     [[("Open-Loop\naiohttp", {"bold": True, "color": BLUE, "size": 8.0})]], margins=(0, 0, 0, 0), spacing=0.90)
text((I2X + 0.08, I2Y + 0.48, I2W - 0.16, 1.00),
     [[("Frozen trace.csv\n+ SHA-256 hash", {"size": 7.2})],
      [("120 s warmup @ 4 RPS\n\u2192 300 / 420 / 1800 s", {"color": MUTED, "size": 7.0})],
      [("Guard: p99 \u2264 100 ms", {"bold": True, "color": ROSE, "size": 7.2})]],
     margins=(0, 0, 0, 0), spacing=0.98)

# Module 2C: NodePort + Elastic php-apache Pod Fleet (CENTERPIECE K8s WIDGET!)
K2X, K2Y, K2W, K2H = I2X + I2W + 0.26, P2Y + 0.30, 2.74, 1.54
box(K2X, K2Y, K2W, K2H, fill="FFFFFF", line=TEAL, lw=1.25, radius=0.08, dash=MSO_LINE.DASH)
# NodePort pill top-left
box(K2X + 0.08, K2Y + 0.08, 0.34, 0.28, fill="CCFBF1", line=TEAL, lw=0.9, shape=MSO_SHAPE.HEXAGON)
text((K2X + 0.08, K2Y + 0.08, 0.34, 0.28), [[("SVC", {"bold": True, "color": TEAL, "size": 6.4})]],
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
text((K2X + 0.46, K2Y + 0.06, K2W - 0.54, 0.34),
     [[("NodePort 30080\u219218080  |  php-apache", {"bold": True, "color": TEAL, "size": 7.9})],
      [("200m req / 500m lim CPU  \u2022  1\u201320 pods", {"color": MUTED, "size": 6.9})]],
     margins=(0, 0, 0, 0), spacing=0.90)

# 5 3D pod cubes + CPU load bars
pods2 = [
    ("P1", "5EEAD4", TEAL, 0.72, TEAL),
    ("P2", "5EEAD4", TEAL, 0.78, TEAL),
    ("P3", "5EEAD4", TEAL, 0.88, ROSE),
    ("P4", "FDE68A", AMBER, 0.28, AMBER),
    ("..20", "E2E8F0", "94A3B8", 0.0, "94A3B8"),
]
for k, (lbl, fc, lc, util, bc) in enumerate(pods2):
    px = K2X + 0.14 + k * 0.50
    py = K2Y + 0.46
    box(px, py, 0.38, 0.38, fill=fc, line=lc, lw=0.85, shape=MSO_SHAPE.CUBE)
    text((px - 0.02, py + 0.07, 0.36, 0.26), [[(lbl, {"bold": True, "color": INK, "size": 6.6})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    box(px, py + 0.42, 0.36, 0.08, fill="E2E8F0", radius=0.02)
    if util > 0:
        box(px, py + 0.42, 0.36 * util, 0.08, fill=bc, radius=0.02)

# Readiness probe heartbeat bar inside K2
box(K2X + 0.10, K2Y + 1.02, K2W - 0.20, 0.44, fill=ROSE_BG, line="FDA4AF", lw=0.8, radius=0.05)
hx, hy = K2X + 0.16, K2Y + 1.24
poly([(hx, hy), (hx + 0.10, hy), (hx + 0.15, hy - 0.10), (hx + 0.20, hy + 0.08),
      (hx + 0.25, hy - 0.04), (hx + 0.30, hy), (hx + 0.40, hy)], ROSE, lw=1.3)
text((K2X + 0.60, K2Y + 1.06, K2W - 0.72, 0.36),
     [[("Readiness Delay Sweep (5 / 15 / 25 s)", {"bold": True, "color": ROSE, "size": 7.2})],
      [("Cold pods wait while spikes time out", {"color": SLATE, "size": 6.9})]],
     margins=(0, 0, 0, 0), spacing=0.95)

# Module 2D: metrics-server + Host Headroom Probe
S2X, S2Y, S2W, S2H = K2X + K2W + 0.24, P2Y + 0.30, 1.46, 1.54
box(S2X, S2Y, S2W, S2H, fill="FFFFFF", line=TEAL, lw=1.05, radius=0.07)
# Gauge icon
box(S2X + 0.50, S2Y + 0.10, 0.44, 0.44, fill="CCFBF1", line=TEAL, lw=1.0, shape=MSO_SHAPE.OVAL)
arrow(S2X + 0.72, S2Y + 0.32, S2X + 0.87, S2Y + 0.18, color=ROSE, lw=1.3)
text((S2X + 0.08, S2Y + 0.58, S2W - 0.16, 0.90),
     [[("metrics-server", {"bold": True, "color": TEAL, "size": 7.9})],
      [("v0.7.1  (15 s CPU)", {"size": 7.1})],
      [("Host probe (5 s):\nload1, RAM, PSI", {"color": MUTED, "size": 7.0})]],
     align=PP_ALIGN.CENTER, margins=(0, 0, 0, 0), spacing=0.95)

# Horizontal data-plane arrows
arrow(W2X + W2W + 0.02, P2Y + 1.07, I2X - 0.02, P2Y + 1.07, color=BLUE, lw=1.6)
arrow(I2X + I2W + 0.02, P2Y + 1.07, K2X - 0.02, P2Y + 1.07, color=BLUE, lw=1.7)
arrow(K2X + K2W + 0.02, P2Y + 1.07, S2X - 0.02, P2Y + 1.07, color=TEAL, lw=1.6)

# =====================================================================
# VERTICAL CLOSED CONTROL LOOP BETWEEN PLANE 1 AND PLANE 2!
# =====================================================================
# 1. UP arrow: metrics-server (Plane 2) -> Control Plane (CPU Utilization Metrics)
up_x = S2X + S2W / 2
arrow(up_x, P2Y - 0.02, up_x, P1Y + P1H + 0.02, color=TEAL, lw=2.0)
tag(up_x - 1.48, P1Y + P1H + 0.09, 2.22, 0.22, "CPU Utilization Metrics (15 s window)", TEAL, "FFFFFF", size=6.9)

# 2. DOWN arrow: Control Plane (HPA/PHPA) -> php-apache Pod Fleet (Replica Actuation R_des)
dn_x = K2X + K2W / 2 - 0.25
arrow(dn_x, P1Y + P1H + 0.02, dn_x, P2Y - 0.02, color=VIOLET, lw=2.0, dash=MSO_LINE.DASH)
tag(dn_x - 1.38, P1Y + P1H + 0.09, 2.66, 0.22, "Replica Actuation: Scale Deployment R_des \u2208 [R_min, 20]", VIOLET, "FFFFFF", size=6.8)

# =====================================================================
# PLANE 3 (BOTTOM): INTEGRITY VERIFICATION & EVALUATION PLANE
# =====================================================================
P3Y, P3H = 5.08, 1.54
box(PX, P3Y, PW, P3H, fill=EMERALD_BG, line=EMERALD_BD, lw=1.25, radius=0.10)
vertical_spine(PX, P3Y, 0.34, P3H, "AUDIT & EVAL PLANE", EMERALD)

# Stage 3A: 15-Check Integrity Gate
E1X, E1Y, E1W, E1H = PX + 0.44, P3Y + 0.14, 2.66, 1.26
box(E1X, E1Y, E1W, E1H, fill="FFFFFF", line=EMERALD, lw=1.0, radius=0.07)
text((E1X + 0.08, E1Y + 0.04, E1W - 0.16, 0.20),
     [[("15-Check Automated Integrity Gate", {"bold": True, "color": EMERALD, "size": 8.0})]], margins=(0, 0, 0, 0))
dia = box(E1X + 0.12, E1Y + 0.34, 0.50, 0.50, fill=EMERALD_BG, line=EMERALD, lw=1.0, shape=MSO_SHAPE.DIAMOND)
text(dia, [[("15?", {"bold": True, "color": EMERALD, "size": 7.6})]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
tag(E1X + 0.70, E1Y + 0.28, 1.84, 0.21, "7 Client Checks \u2192 REJECT", ROSE, "FFFFFF", size=6.8)
tag(E1X + 0.70, E1Y + 0.53, 1.84, 0.21, "8 Cluster Checks \u2192 INCONCL.", AMBER, "FFFFFF", size=6.8)
tag(E1X + 0.70, E1Y + 0.78, 1.84, 0.21, "All Pass (339/339) \u2192 ACCEPT", EMERALD, "FFFFFF", size=6.8)
text((E1X + 0.10, E1Y + 1.03, E1W - 0.20, 0.20),
     [[("Zero telemetry imputation; rejected runs archived", {"color": MUTED, "size": 6.8})]], margins=(0, 0, 0, 0))

# Stage 3B: Mathematical Metric Core
E2X, E2Y, E2W, E2H = E1X + E1W + 0.26, P3Y + 0.14, 2.84, 1.26
box(E2X, E2Y, E2W, E2H, fill="FFFFFF", line=STEEL, lw=1.0, radius=0.07)
text((E2X + 0.08, E2Y + 0.04, E2W - 0.16, 0.20),
     [[("SLO-Feasible Metrics & Bootstrap Statistics", {"bold": True, "color": NAVY, "size": 8.0})]], margins=(0, 0, 0, 0))
text((E2X + 0.08, E2Y + 0.28, E2W - 0.16, 0.94),
     [[("\u2022 Ready pod-s P (trapezoidal), hot CPU > 160m", {"size": 7.2})],
      [("\u2022 Error E (all reqs), p95 (HTTP 200), SLO > 0.5 s", {"size": 7.2})],
      [("\u2022 REI = (1 \u2212 E) / \u03bc", {"bold": True, "color": TEAL, "size": 7.4}), ("ready", {"sub": True, "bold": True, "color": TEAL, "size": 6.2}),
       ("   |   REI", {"bold": True, "color": EMERALD, "size": 7.4}), ("\u03b5", {"sub": True, "bold": True, "color": EMERALD, "size": 6.4}),
       (" iff E \u2264 \u03b5", {"bold": True, "color": EMERALD, "size": 7.4})],
      [("\u2022 5,000-resample 95% bootstrap CIs & Cohen's d", {"size": 7.2})]],
     margins=(0, 0, 0, 0), spacing=1.02)

# Stage 3C: Pareto & Frontier Output Widget
E3X, E3Y, E3W, E3H = E2X + E2W + 0.26, P3Y + 0.14, 2.34, 1.26
box(E3X, E3Y, E3W, E3H, fill="FFFFFF", line=EMERALD, lw=1.0, radius=0.07)
text((E3X + 0.08, E3Y + 0.04, E3W - 0.16, 0.20),
     [[("Headline Empirical Outputs", {"bold": True, "color": EMERALD, "size": 8.0})]], margins=(0, 0, 0, 0))
# Mini Pareto curve left inside E3
px0, py0 = E3X + 0.16, E3Y + 1.06
arrow(px0, py0, px0 + 0.78, py0, color=SLATE, lw=1.0)
arrow(px0, py0, px0, py0 - 0.68, color=SLATE, lw=1.0)
poly([(px0 + 0.10, py0 - 0.58), (px0 + 0.26, py0 - 0.30), (px0 + 0.46, py0)], "94A3B8", lw=1.1)
for dx, dy, col in [(0.10, 0.58, BLUE), (0.26, 0.30, VIOLET), (0.46, 0.0, EMERALD), (0.64, 0.18, ROSE)]:
    box(px0 + dx - 0.035, py0 - dy - 0.035, 0.07, 0.07, fill=col, shape=MSO_SHAPE.OVAL)
text((E3X + 0.98, E3Y + 0.28, 1.30, 0.94),
     [[("Seasonal:", {"bold": True, "color": BLUE, "size": 7.1}), (" 70% HPA\nwins (0% err, REI 0.33)", {"size": 6.9})],
      [("Burst:", {"bold": True, "color": EMERALD, "size": 7.1}), (" min5 floor hits\n0% err (non-dominated)", {"size": 6.9})],
      [("30 min:", {"bold": True, "color": AMBER, "size": 7.1}), (" +50% valley tax", {"size": 6.9})]],
     margins=(0, 0, 0, 0), spacing=0.94)

arrow(E1X + E1W + 0.02, P3Y + 0.77, E2X - 0.02, P3Y + 0.77, color=EMERALD, lw=1.6)
arrow(E2X + E2W + 0.02, P3Y + 0.77, E3X - 0.02, P3Y + 0.77, color=EMERALD, lw=1.6)

# Vertical arrows from Plane 2 -> Plane 3!
# Client request logs from aiohttp down to Integrity Gate
arrow(I2X + I2W / 2, P2Y + P2H + 0.02, I2X + I2W / 2, P3Y - 0.02, color=BLUE, lw=1.7, dash=MSO_LINE.DASH)
tag(I2X - 0.34, P2Y + P2H + 0.04, 2.18, 0.20, "Per-request HTTP logs (status, p95)", BLUE, "FFFFFF", size=6.6)
# Cluster metrics/scaling logs from metrics-server down to Metric Core
arrow(S2X + 0.20, P2Y + P2H + 0.02, S2X + 0.20, P3Y - 0.02, color=TEAL, lw=1.7)
tag(S2X - 1.24, P2Y + P2H + 0.04, 2.10, 0.20, "Replica, CPU & host logs (5 s)", TEAL, "FFFFFF", size=6.6)

# =====================================================================
# RIGHT RAIL: STRATIFIED EXPERIMENTAL CAMPAIGN MATRIX
# =====================================================================
box(RAIL_X, P1Y, RAIL_W, (P3Y + P3H) - P1Y, fill="F8FAFC", line="94A3B8", lw=1.2, radius=0.10)
box(RAIL_X, P1Y, RAIL_W, 0.34, grad=(NAVY, STEEL, 0), radius=0.09)
text((RAIL_X + 0.08, P1Y, RAIL_W - 0.16, 0.34),
     [[("Experimental Evidence Matrix", {"bold": True, "color": "FFFFFF", "size": 9.0})]],
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))

campaigns = [
    ("1. Core & Ablation (Phases A\u2013F)", "155 / 155 ACCEPT", VIOLET, VIOLET_BG,
     "Core QoS (n=5), 1-factor ablations (n=3), 50\u201380% target sweep, static oracle, matched floor min5/7, RPS sweeps."),
    ("2. Extended Suite (4-vCPU VM)", "184 / 184 ACCEPT", AMBER, AMBER_BG,
     "15 s cadence, Linear PHPA, Azure 2024 LLM, 30 min composite, and 15 s / 25 s cold-start readiness sweep (33 runs)."),
    ("3. Multi-Pattern Protocol B", "22 Accepted Runs", TEAL, TEAL_BG,
     "NASA HTTP (n=3/2/3), Alibaba, On/Off, Growing, 1,200 s Stepped, Chaotic & Guarded Chaotic replays."),
    ("4. Historical Protocol A", "18 Runs (n=3)", BLUE, BLUE_BG,
     "120 s capacity-only baseline replication on seasonal & burst: 70% HPA flips HW's capacity advantage."),
    ("5. Offline & Trace Audit (RQ3)", "600 D1 + 42 D2", EMERALD, EMERALD_BG,
     "Rolling 15/60 min MAE across 5 models (persistence wins 4/6); NASA/Alibaba held-out; D2 timing audit."),
]

cy = P1Y + 0.44
ch = 1.03
cg = 0.09
for title, badge, col, bgc, desc in campaigns:
    box(RAIL_X + 0.10, cy, RAIL_W - 0.20, ch, fill="FFFFFF", line=col, lw=0.95, radius=0.07)
    box(RAIL_X + 0.10, cy + 0.06, 0.06, ch - 0.12, fill=col, radius=0.02)
    text((RAIL_X + 0.21, cy + 0.04, RAIL_W - 0.36, 0.20),
         [[(title, {"bold": True, "color": col, "size": 7.8})]], margins=(0, 0, 0, 0))
    tag(RAIL_X + 0.21, cy + 0.25, 1.24, 0.18, badge, bgc, col, size=6.6)
    text((RAIL_X + 0.21, cy + 0.46, RAIL_W - 0.34, 0.54),
         [[(desc, {"color": SLATE, "size": 6.9})]], margins=(0, 0, 0, 0), spacing=0.95)
    cy += ch + cg

# Connecting subtle bracket arrow from Planes to Evidence Matrix
arrow(PX + PW + 0.01, P2Y + P2H / 2, RAIL_X - 0.01, P2Y + P2H / 2, color=NAVY, lw=1.8)

prs.save(OUT)
print("wrote", OUT)
