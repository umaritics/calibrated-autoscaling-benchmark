#!/usr/bin/env python3
"""Build the editable methodology framework diagram (Fig. 1) as a PowerPoint slide.

Every element is a native PowerPoint shape (boxes, text, arrows, sparklines),
so the diagram can be tweaked by hand in PowerPoint. Export to PDF with
scripts/export_framework_pdf.ps1 (uses the installed PowerPoint) and the PDF
is picked up by main.tex as figures/fig_framework.pdf.
"""

from __future__ import annotations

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
OUT_DIR = REPO / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "fig_framework.pptx"

W, H = 11.0, 5.25
FONT = "Calibri"


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h.lstrip("#"))


PAL = {
    "blue": ("1D4ED8", "3B82F6", "EFF6FF", "1E3A8A"),
    "cyan": ("0E7490", "06B6D4", "ECFEFF", "164E63"),
    "teal": ("0F766E", "14B8A6", "F0FDFA", "134E4A"),
    "purple": ("6D28D9", "8B5CF6", "F5F3FF", "4C1D95"),
    "amber": ("B45309", "F59E0B", "FFFBEB", "78350F"),
    "green": ("047857", "10B981", "ECFDF5", "064E3B"),
    "rose": ("BE123C", "F43F5E", "FFF1F2", "881337"),
    "slate": ("334155", "64748B", "F8FAFC", "0F172A"),
}
INK = "1F2937"

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
slide = prs.slides.add_slide(prs.slide_layouts[6])
S = slide.shapes


# ----------------------------------------------------------------- helpers
def _no_shadow(shape):
    """Drop the theme style reference so no theme shadow/line leaks in."""
    style = shape._element.find(qn("p:style"))
    if style is not None:
        shape._element.remove(style)


def box(x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, grad=None, dash=None):
    shp = S.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = min(0.5, radius / min(w, h))
    if grad:
        shp.fill.gradient()
        shp.fill.gradient_angle = grad[2] if len(grad) > 2 else 0
        st = shp.fill.gradient_stops
        st[0].color.rgb = rgb(grad[0])
        st[0].position = 0.0
        st[1].color.rgb = rgb(grad[1])
        st[1].position = 1.0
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
    _no_shadow(shp)
    shp.text_frame.text = ""
    return shp


def text(shp_or_xywh, runs, size=8.5, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         margins=(0.05, 0.03, 0.05, 0.03), spacing=1.0):
    """runs: list of paragraphs; each paragraph is a list of (text, dict(bold,color,size,italic))."""
    if isinstance(shp_or_xywh, tuple):
        x, y, w, h = shp_or_xywh
        shp = S.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    else:
        shp = shp_or_xywh
    tf = shp.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.vertical_anchor = anchor
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (Inches(m) for m in margins)
    first = True
    for para in runs:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.line_spacing = spacing
        if isinstance(para, str):
            para = [(para, {})]
        for t, st in para:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = FONT
            f.size = Pt(st.get("size", size))
            f.bold = st.get("bold", False)
            f.italic = st.get("italic", False)
            f.color.rgb = rgb(st.get("color", color))
    return shp


def _line_end(line_elm, kind="triangle", where="tailEnd"):
    end = line_elm.find(qn(f"a:{where}"))
    if end is None:
        end = etree.SubElement(line_elm, qn(f"a:{where}"))
    end.set("type", kind)
    end.set("w", "med")
    end.set("len", "med")


def arrow(x1, y1, x2, y2, color="334155", lw=1.75, dash=None, both=False):
    c = S.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    if dash:
        c.line.dash_style = dash
    ln = c.line._get_or_add_ln()
    _line_end(ln, "triangle", "tailEnd")
    if both:
        _line_end(ln, "triangle", "headEnd")
    return c


def polyline(points, color, lw=1.2, closed=False, fill=None, arrow_end=False, dash=None):
    E = 914400
    x0, y0 = int(round(points[0][0] * E)), int(round(points[0][1] * E))
    fb = S.build_freeform(x0, y0, scale=1.0)
    fb.add_line_segments([(int(round(px * E)), int(round(py * E))) for px, py in points[1:]], close=closed)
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
        _line_end(shp.line._get_or_add_ln(), "triangle", "tailEnd")
    _no_shadow(shp)
    return shp


def pill(cx, cy, w, h, label, color, size=7.5, fg="FFFFFF", bold=True):
    b = box(cx - w / 2, cy - h / 2, w, h, fill=color, radius=h / 2)
    text(b, [[(label, {"bold": bold, "color": fg, "size": size})]], align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, margins=(0.02, 0.0, 0.02, 0.0), spacing=0.9)
    return b


# ----------------------------------------------------------------- layout
TOP, BOT = 0.50, 3.92
HDR = 0.40
GAP = 0.45
COLS = [("blue", 1.90), ("cyan", 1.52), ("teal", 1.80), ("purple", 2.04), ("green", 1.62)]
TITLES = ["Workload sources", "Open-loop load", "Kubernetes testbed", "Controller under test", "Integrity & metrics"]
xs = []
cx = 0.13
for _, w in COLS:
    xs.append(cx)
    cx += w + GAP

# background canvas
bg = box(0.0, 0.0, W, H, grad=("FFFFFF", "F1F5F9", 90), shape=MSO_SHAPE.RECTANGLE)

for i, ((col, w), title) in enumerate(zip(COLS, TITLES)):
    dark, mid, light, deep = PAL[col]
    x = xs[i]
    box(x, TOP, w, BOT - TOP, fill=light, line=mid, lw=1.25, radius=0.12)
    hb = box(x, TOP, w, HDR, grad=(dark, mid, 0), radius=0.12)
    text(hb, [[(title, {"bold": True, "color": "FFFFFF", "size": 10.5})]], align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.MIDDLE, margins=(0.36, 0, 0.04, 0))
    nb = box(x + 0.07, TOP + 0.075, 0.25, 0.25, fill="FFFFFF", shape=MSO_SHAPE.OVAL)
    text(nb, [[(str(i + 1), {"bold": True, "color": dark, "size": 10})]], align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))


def card(i, y, h, title, lines, col=None, icon_w=0.0, title_size=9.6, body_size=8.6):
    col = col or COLS[i][0]
    dark, mid, light, deep = PAL[col]
    x = xs[i] + 0.08
    w = COLS[i][1] - 0.16
    box(x, y, w, h, fill="FFFFFF", line=mid, lw=1.0, radius=0.07)
    box(x, y + 0.06, 0.05, h - 0.12, fill=dark, radius=0.025)  # accent bar
    paras = [[(title, {"bold": True, "color": deep, "size": title_size})]]
    for ln in lines:
        paras.append([(ln, {"size": body_size, "color": INK})] if isinstance(ln, str) else ln)
    text((x + 0.08 + icon_w, y + 0.01, w - 0.1 - icon_w, h - 0.02), paras, spacing=0.92)
    return x, y, w, h


Y0 = TOP + HDR + 0.08
G = 0.075

# ---------------------------------------------------------------- column 1
x, y, w, h = card(0, Y0, 1.28, "D1 synthetic patterns", [])
spark = [
    ("seasonal", "1D4ED8", lambda t: 0.5 + 0.42 * __import__("math").sin(t * 6.283 * 1.5)),
    ("burst", "BE123C", lambda t: 0.15 + (0.8 if 0.42 < t < 0.55 else 0.0)),
    ("on/off", "0F766E", lambda t: 0.15 + (0.7 if 0.25 < t < 0.7 else 0.0)),
    ("growing", "047857", lambda t: 0.1 + 0.8 * t),
    ("stepped", "6D28D9", lambda t: 0.12 + 0.28 * min(2, int(t * 3))),
    ("chaotic", "B45309", lambda t: 0.5 + 0.38 * __import__("math").sin(t * 37) * __import__("math").cos(t * 11)),
]
sw, sh = 0.70, 0.16
for k, (name, colr, fn) in enumerate(spark):
    r, c = divmod(k, 2)
    ox = x + 0.13 + c * (sw + 0.12)
    oy = y + 0.44 + r * 0.32
    box(ox - 0.02, oy - 0.02, sw + 0.04, sh + 0.04, fill="F8FAFC", line="E2E8F0", lw=0.5, radius=0.03)
    n = 40
    pts = []
    for j in range(n + 1):
        t = j / n
        v = max(0.02, min(0.98, fn(t)))
        pts.append((ox + t * sw, oy + sh - v * sh))
    if name in ("burst", "on/off", "stepped"):
        # crisp steps
        pts2 = [pts[0]]
        for p in pts[1:]:
            pts2.append((p[0], pts2[-1][1]))
            pts2.append(p)
        pts = pts2
    polyline(pts, colr, lw=1.25)
    text((ox, oy - 0.155, sw, 0.13), [[(name, {"size": 6.8, "color": colr, "bold": True})]],
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.BOTTOM, margins=(0, 0, 0, 0), spacing=0.8)

y2 = Y0 + 1.28 + G
x, y, w, h = card(0, y2, 0.86, "Real-world traces",
                  ["NASA HTTP, July 1995", "Alibaba v2018 container", "Azure LLM trace, 2024"], icon_w=0.32)
cyl = box(x + 0.11, y + 0.3, 0.24, 0.32, fill="BFDBFE", line="1D4ED8", lw=1.0, shape=MSO_SHAPE.CAN)

y3 = y2 + 0.86 + G
card(0, y3, BOT - 0.08 - y3, "Frozen schedule",
     ["10 s bins mapped to 20\u201380 RPS", "trace.csv + SHA-256 hash"])

# ---------------------------------------------------------------- column 2
x, y, w, h = card(1, Y0, 0.98, "aiohttp dispatcher",
                  ["timestamp-driven,", "open-loop requests"])
bolt = box(x + w - 0.36, y + 0.56, 0.24, 0.36, fill="FDE68A", line="B45309", lw=0.9, shape=MSO_SHAPE.LIGHTNING_BOLT)
y2 = Y0 + 0.98 + G
card(1, y2, 0.86, "Run timeline", ["120 s warm-up at 4 RPS", "then 300 s measured", "(420 s / 1,200 s replays)"])
y3 = y2 + 0.86 + G
x, y, w, h = card(1, y3, BOT - 0.08 - y3, "Client guard", ["dispatch p99 \u2264 100 ms", "host load and memory", "sampled every 5 s"])

# ---------------------------------------------------------------- column 3
x, y, w, h = card(2, Y0, 0.78, "kind v1.32.2, one node",
                  ["8 vCPU, 19.2 GiB RAM", "NodePort 30080 \u2192 18080"])
y2 = Y0 + 0.78 + G
x, y, w, h = card(2, y2, 1.14, "php-apache Deployment", [])
for k in range(5):
    cube = box(x + 0.12 + k * 0.3, y + 0.29, 0.24, 0.24, fill="99F6E4" if k < 3 else "E2E8F0",
               line="0F766E" if k < 3 else "94A3B8", lw=0.8, shape=MSO_SHAPE.CUBE)
text((x + 0.1, y + 0.55, w - 0.12, 0.58),
     [[("1\u201320 pods (R", {"size": 8.0}), ("min", {"size": 6.5}), ("\u2026R", {"size": 8.0}), ("max", {"size": 6.5}), (")", {"size": 8.0})],
      [("200m req / 500m limit CPU", {"size": 8.0})],
      [("readiness probe every 5 s", {"size": 8.0})]], spacing=0.92)
y3 = y2 + 1.14 + G
x, y, w, h = card(2, y3, BOT - 0.08 - y3, "metrics-server v0.7.1",
                  ["15 s CPU window", "clean state reset", "before every run"])
gauge = box(x + w - 0.38, y + 0.4, 0.28, 0.28, fill="CCFBF1", line="0F766E", lw=0.9, shape=MSO_SHAPE.OVAL)
arrow(x + w - 0.24, y + 0.54, x + w - 0.14, y + 0.44, color="BE123C", lw=1.1)

# ---------------------------------------------------------------- column 4
x, y, w, h = card(3, Y0, 1.16, "Reactive HPA (autoscaling/v2)",
                  ["Soft: 50% target, 60 s down", "Tuned: 70%, 300 s, +4 pods/60 s",
                   "Target sweep 60% / 80%", "One-factor ablations",
                   "Matched floor R\u2098\u1d62\u2099 = 5, 7"], col="purple")
y2 = Y0 + 1.16 + G
x, y, w, h = card(3, y2, 1.12, "Predictive PHPA (jthomperoo)",
                  ["Holt\u2013Winters \u03b1=0.9, \u03b2=0.2, \u03b3=0.3", "m = 6 or 8; 50% or 70% target",
                   "10 s or 15 s sync period", "Linear PHPA, 50% / 70%"], col="amber")
y3 = y2 + 1.12 + G
# icons: feedback loop in HPA card, forecast sketch in PHPA card
loop = S.add_shape(MSO_SHAPE.CIRCULAR_ARROW, Inches(xs[3] + COLS[3][1] - 0.5), Inches(Y0 + 0.78), Inches(0.32), Inches(0.32))
loop.fill.solid(); loop.fill.fore_color.rgb = rgb("8B5CF6"); loop.line.fill.background(); _no_shadow(loop)
fx, fy = xs[3] + COLS[3][1] - 0.62, y2 + 1.0
polyline([(fx, fy), (fx + 0.1, fy - 0.08), (fx + 0.2, fy - 0.04), (fx + 0.3, fy - 0.16)], "B45309", lw=1.4)
polyline([(fx + 0.3, fy - 0.16), (fx + 0.44, fy - 0.27)], "BE123C", lw=1.4, dash=MSO_LINE.DASH)
box(fx + 0.41, fy - 0.3, 0.06, 0.06, fill="BE123C", shape=MSO_SHAPE.OVAL)
card(3, y3, BOT - 0.08 - y3, "Static pool (control)", ["6 or 8 fixed pods, sized from HW"], col="slate")

# ---------------------------------------------------------------- column 5
x, y, w, h = card(4, Y0, 1.06, "15-check gate", [])
pill(x + w / 2 + 0.02, y + 0.39, w - 0.2, 0.17, "7 client checks \u2192 REJECT", "BE123C", size=7.0)
pill(x + w / 2 + 0.02, y + 0.6, w - 0.2, 0.17, "8 cluster checks \u2192 INCONCL.", "B45309", size=7.0)
pill(x + w / 2 + 0.02, y + 0.81, w - 0.2, 0.17, "all pass \u2192 ACCEPT", "047857", size=7.0)
y2 = Y0 + 1.06 + G
card(4, y2, 0.98, "Per-run metrics",
     ["error %, p95, SLO > 0.5 s", "pod-s, cost per success", "REI and REI\u03b5", "(\u03b5 = error budget)"])
y3 = y2 + 0.98 + G
x, y, w, h = card(4, y3, BOT - 0.08 - y3, "Statistics", ["bootstrap 95% CI", "(5,000 resamples)", "Pareto frontier"], icon_w=0.36)
ax0, ay0 = x + 0.1, y + 0.62
polyline([(ax0, ay0 - 0.36), (ax0, ay0), (ax0 + 0.32, ay0)], "475569", lw=0.9)
polyline([(ax0 + 0.04, ay0 - 0.32), (ax0 + 0.1, ay0 - 0.14), (ax0 + 0.18, ay0 - 0.07), (ax0 + 0.3, ay0 - 0.03)], "047857", lw=1.2)
for px, py, cc in [(0.09, 0.2, "BE123C"), (0.17, 0.1, "1D4ED8"), (0.22, 0.22, "B45309")]:
    box(ax0 + px - 0.025, ay0 - py - 0.025, 0.05, 0.05, fill=cc, shape=MSO_SHAPE.OVAL)

# ---------------------------------------------------------------- inter-stage arrows
MID = (TOP + BOT) / 2 + 0.1


def gap_arrow(i, y, label, color="334155", dash=None, reverse=False, label_dy=-0.2):
    x1 = xs[i] + COLS[i][1] + 0.02
    x2 = xs[i + 1] - 0.02
    if reverse:
        arrow(x2, y, x1, y, color=color, dash=dash, lw=1.75)
    else:
        arrow(x1, y, x2, y, color=color, dash=dash, lw=1.75)
    text((x1 - 0.06, y + label_dy - 0.12, x2 - x1 + 0.12, 0.3), [[(label, {"size": 7.0, "bold": True, "color": color})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM, margins=(0, 0, 0, 0), spacing=0.85)


gap_arrow(0, MID, "frozen\nschedule")
gap_arrow(1, MID, "HTTP\nrequests")
gap_arrow(2, MID - 0.55, "CPU\nutil.", color="0F766E")
gap_arrow(2, MID + 0.55, "replica\nscaling", color="6D28D9", dash=MSO_LINE.DASH, reverse=True, label_dy=0.36)
gap_arrow(3, MID, "scaling\nevents")

# client log path over the top: column 2 -> column 5
x_from = xs[1] + COLS[1][1] / 2
x_to = xs[4] + COLS[4][1] / 2
polyline([(x_from, TOP - 0.02), (x_from, 0.2), (x_to, 0.2), (x_to, TOP - 0.03)], "0E7490", lw=1.5,
         dash=MSO_LINE.DASH, arrow_end=True)
pill((x_from + x_to) / 2, 0.2, 2.6, 0.22, "per-request log: status code, latency, dispatch delay", "0E7490", size=7.5)

# ---------------------------------------------------------------- evidence strip
SY, SH = BOT + 0.17, H - BOT - 0.27
box(0.13, SY, W - 0.26, SH, grad=("1E293B", "334155", 0), radius=0.1)
text((0.2, SY, 1.05, SH), [[("Evidence", {"bold": True, "color": "FFFFFF", "size": 10})],
                           [("base", {"bold": True, "color": "FFFFFF", "size": 10})],
                           [("RQ1\u2013RQ3", {"color": "CBD5E1", "size": 7.5})]], anchor=MSO_ANCHOR.MIDDLE)
chips = [
    ("Protocol A", "120 s capacity runs", "seasonal, burst (n=3)", "1D4ED8"),
    ("Revision campaign", "Phases A\u2013F, 155 runs", "randomized order", "6D28D9"),
    ("Expansion v2", "151 runs: cadence, Linear,", "Azure 2024, 30 min mix", "B45309"),
    ("Protocol B replays", "NASA, Alibaba, on/off,", "growing, stepped, chaotic", "0F766E"),
    ("Offline forecasts", "600 D1 scenarios, 42 D2", "traces, NASA, Alibaba", "047857"),
]
cx0 = 1.2
cw = (W - 0.26 - (cx0 - 0.13) - 0.1 - 0.08 * (len(chips) - 1)) / len(chips)
for k, (t1, t2, t3, cc) in enumerate(chips):
    xx = cx0 + k * (cw + 0.08)
    b = box(xx, SY + 0.1, cw, SH - 0.2, fill="FFFFFF", radius=0.07)
    box(xx, SY + 0.1, cw, 0.07, fill=cc, radius=0.03)
    text((xx + 0.04, SY + 0.17, cw - 0.08, SH - 0.28),
         [[(t1, {"bold": True, "color": cc, "size": 10})], [(t2, {"size": 8.6})], [(t3, {"size": 8.6})]],
         anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, spacing=0.9)

prs.save(OUT)
print("wrote", OUT)
