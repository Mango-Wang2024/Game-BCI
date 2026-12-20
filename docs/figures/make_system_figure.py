"""Draws docs/figures/system_overview.png (system, one trial, decoding principle).

Usage: python docs/figures/make_system_figure.py     (run from the repository root)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

NAVY, TEAL, VIOLET, GREY, DARK = "#1F3A5F", "#1F3A5F", "#9AA4B1", "#A9B4C2", "#222222"
SKY = "#5B9BD5"
plt.rcParams.update({"font.size": 9.5, "font.family": ["Liberation Sans", "DejaVu Sans"], "axes.linewidth": 0.6})
ROOT = Path(__file__).resolve().parents[2]
codes = json.load(open(ROOT / "Assets" / "Resources" / "cvep_codes_unity.json"))
V = np.array([codes[f"code{k}"] for k in codes["subset"]])

fig = plt.figure(figsize=(12.5, 11.4), dpi=200)
gs = fig.add_gridspec(3, 2, height_ratios=[1.85, 0.55, 1.15], width_ratios=[1.0, 1.05], hspace=0.36, wspace=0.14,
                      left=0.075, right=0.985, top=0.94, bottom=0.06)


def header(ax, letter, title, dy=0.02, x=0.012):
    p = ax.get_position()
    fig.text(x, p.y1 + dy, letter, fontsize=15, fontweight="bold")
    fig.text(x + 0.023, p.y1 + dy + 0.001, title, fontsize=11.5, fontweight="bold")


def box(ax, x, y, w, h, title, lines, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc="white", ec=color, lw=1.3))
    ax.add_patch(Rectangle((x, y + h - 0.55), w, 0.55, fc=color, ec=color, lw=1.3))
    ax.text(x + w / 2, y + h - 0.275, title, ha="center", va="center", color="white", fontweight="bold", fontsize=12)
    ax.text(x + w / 2, y + (h - 0.55) / 2, lines, ha="center", va="center", fontsize=11.5, color=DARK, linespacing=1.45)


def link(ax, a, b, text, dy=0.14, color=DARK, rad=0.0, va="bottom"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=11, lw=1.1, color=color,
                                 connectionstyle=f"arc3,rad={rad}"))
    ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + dy, text, ha="center", va=va, fontsize=10, color=color, linespacing=1.2)


# ---------------- a  architecture
a = fig.add_subplot(gs[0, :]); a.set_xlim(0, 16); a.set_ylim(-0.1, 8.5); a.axis("off")
INK = "#1F2A3C"
ONL, SYN, CAL = "#178A78", "#3F51A3", "#DBA032"
TXT = {ONL: "#178A78", SYN: "#3F51A3", CAL: "#B07A10"}
BADGE = {ONL: "#DCF2EE", CAL: "#FDF0D5"}
a.add_patch(Rectangle((0, -0.1), 16, 8.6, fc="#F7F9FC", ec="none", zorder=0))
PAD = 0.04   # FancyBboxPatch pad, so arrows stop exactly at the visible border


def node(x, y, w, h, title, lines, badge=None, color=ONL):
    a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.1", fc="white", ec=INK,
                               lw=1.5, zorder=3))
    top = y + h
    a.text(x + w / 2, top - 0.42, title, ha="center", va="center", fontsize=12.5, fontweight="bold", color=INK, zorder=4)
    for k, line in enumerate(lines):
        a.text(x + w / 2, top - 0.9 - 0.36 * k, line, ha="center", va="center", fontsize=10, color="#333C4A", zorder=4)
    if badge:
        a.text(x + w / 2, y + 0.38, badge, ha="center", va="center", fontsize=9, fontweight="bold", color=TXT[color], zorder=4,
               bbox=dict(boxstyle="round,pad=0.3", fc=BADGE[color], ec="none"))


def route(points, color):
    if len(points) > 2:
        xs, ys = zip(*points[:-1])
        a.plot(xs, ys, color=color, lw=2.0, solid_joinstyle="miter", solid_capstyle="butt", zorder=2)
    a.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>", mutation_scale=18, lw=2.0, color=color,
                                shrinkA=0, shrinkB=0, capstyle="butt", joinstyle="miter", zorder=2))


def label(x, y, text, color, ha="center"):
    a.text(x, y, text, ha=ha, va="center", fontsize=9.8, fontweight="bold", color=TXT.get(color, color), zorder=4)


# boxes: (x, y, w, h)
H1, H2 = (0.4, 5.9, 3.1, 1.7), (12.6, 5.9, 3.1, 1.7)
DEC, REC, TRN = (6.2, 5.55, 3.3, 2.45), (0.4, 1.3, 3.3, 2.2), (6.2, 1.3, 3.3, 2.2)
node(*H1, "OpenBCI headset", ["8-channel EEG acquisition", "LSL EEG stream"])
node(*DEC, "c-VEP decoder", ["signal preprocessing", "reconvolution model", "correlation + stopping rule"], "ONLINE", ONL)
node(*H2, "Unity application", ["16 c-VEP targets", "cue, feedback and control"])
node(*REC, "Lab Recorder", ["synchronised EEG + markers", "XDF recording"], "CALIBRATION", CAL)
node(*TRN, "Model training", ["labelled XDF trials", "person-specific rCCA model"], "CALIBRATION", CAL)
L, R = lambda b: b[0] - PAD, lambda b: b[0] + b[2] + PAD
B, T = lambda b: b[1] - PAD, lambda b: b[1] + b[3] + PAD
# online decoding and synchronisation
route([(R(H1), 7.1), (L(DEC), 7.1)], ONL); label(4.85, 7.4, "EEG over LSL", ONL)
route([(L(H2), 7.1), (R(DEC), 7.1)], SYN); label(11.05, 7.4, "trial markers over UDP", SYN)
route([(R(DEC), 6.3), (L(H2), 6.3)], ONL); label(11.05, 6.0, "predicted target over UDP", ONL)
# calibration path (no line crossings: labels run below the bottom row)
route([(1.6, B(H1)), (1.6, T(REC))], CAL); label(1.8, 4.65, "EEG stream", CAL, "left")
route([(14.15, B(H2)), (14.15, 0.6), (2.9, 0.6), (2.9, B(REC))], CAL); label(8.5, 0.32, "cue and trial labels over LSL", CAL)
route([(R(REC), 2.4), (L(TRN), 2.4)], CAL); label(4.95, 2.7, "XDF file", CAL)
route([(7.85, T(TRN)), (7.85, B(DEC))], CAL); label(8.05, 4.45, "load trained model", CAL, "left")
# legend
a.add_patch(FancyBboxPatch((10.2, 1.6), 3.5, 1.6, boxstyle="round,pad=0.04,rounding_size=0.1", fc="white", ec="#C9D1DB",
                           lw=1.0, zorder=3))
for k, (col, lab) in enumerate([(CAL, "calibration path only"), (ONL, "online decoding path"), (SYN, "shared synchronisation")]):
    yy = 2.85 - 0.45 * k
    a.plot([10.5, 11.2], [yy, yy], color=col, lw=2.2, solid_capstyle="butt", zorder=4)
    a.text(11.45, yy, lab, va="center", fontsize=9.5, color="#333C4A", zorder=4)
header(a, "a", "Closed-loop architecture")

# ---------------- b  one trial
b = fig.add_subplot(gs[1, :]); b.set_xlim(0, 16); b.set_ylim(-0.35, 2.0); b.axis("off")
LIGHT, PALE = "#5B7591", "#E3E7EC"
x0 = 0.3
phases = [("Rest", "2 s (from trial 2)", 1.6, PALE, DARK),
          ("Targets flicker, eyes stay on target", "at least 7.0 s", 5.6, NAVY, "white"),
          ("Early stopping", "7.0 to 8.4 s", 1.9, LIGHT, "white"),
          ("Feedback", "0.7 s", 1.4, PALE, DARK),
          ("Car drives to target", "3D view", 3.0, PALE, DARK),
          ("Arrival", "1 s", 1.4, PALE, DARK)]
x = x0
edges = {}
for name, sub, w, col, tc in phases:
    b.add_patch(Rectangle((x, 0.75), w - 0.06, 1.0, fc=col, ec="white", lw=1))
    b.text(x + w / 2, 1.4, name, ha="center", va="center", fontsize=10, fontweight="bold", color=tc)
    b.text(x + w / 2, 1.05, sub, ha="center", va="center", fontsize=8.8, color=tc)
    edges[name] = (x, x + w)
    x += w
b.annotate("", (x, 0.55), (x0, 0.55), arrowprops=dict(arrowstyle="-|>", lw=0.8, color=DARK))
b.text(8, 0.2, "Decision as soon as confidence reaches 95 % (checked every 0.1 s), at the latest at 8.4 s. "
       "Trial 1 is a 12 s warm-up without early stopping.", ha="center", fontsize=9, color=DARK)
b.text(8, -0.2, "One trial = one selection. A session is a sequence of trials (16 in the demo).", ha="center",
       fontsize=9, color=DARK)
header(b, "b", "One trial")

# ---------------- c  codes
c = fig.add_subplot(gs[2, 0])
show = [0, 1, 2, 3, 4, 15]
for row, k in enumerate(show):
    c.imshow(V[k][None, :], aspect="auto", cmap="gray", vmin=0, vmax=1, extent=(0, 2.1, row + 0.82, row + 0.1))
    c.add_patch(Rectangle((0, row + 0.1), 2.1, 0.72, fill=False, ec=GREY, lw=0.5))
c.set_yticks(np.arange(len(show)) + 0.46, [f"target {k + 1}" for k in show]); c.set_ylim(len(show), 0)
c.set_xlabel("Time (s)"); c.spines[["top", "right", "left"]].set_visible(False); c.tick_params(left=False)
c.set_title("Flicker codes of the game (6 of 16 shown)\n126 bits at 60 Hz = one cycle of 2.1 s",
            fontsize=10)
header(c, "c", "Stimulus: one binary code per target", dy=0.062)

# ---------------- d  decoding principle
d = fig.add_subplot(gs[2, 1]); d.set_xlim(0, 10); d.set_ylim(0, 10); d.axis("off")
steps = [("1", "EEG of this trial", "8 channels, 7.0 to 8.4 s (12 s in trial 1)"),
         ("2", "For each of the 16 codes", "fit the model that best explains the EEG"),
         ("3", "Correlation per code", "how well does each code explain the EEG?"),
         ("4", "Decision once confidence reaches 95 %", "highest correlation = selected target")]
y = 9.7
for n, t, s_ in steps:
    d.add_patch(FancyBboxPatch((0.4, y - 1.9), 9.2, 1.9, boxstyle="round,pad=0.0,rounding_size=0.12", fc="white", ec=INK, lw=1.0))
    d.text(1.1, y - 0.95, n, ha="center", va="center", color="white", fontweight="bold", fontsize=10,
           bbox=dict(boxstyle="circle,pad=0.35", fc=NAVY, ec="none"))
    d.text(1.9, y - 0.62, t, va="center", fontsize=10.5, fontweight="bold", color=DARK)
    d.text(1.9, y - 1.32, s_, va="center", fontsize=9.5, color="#333C4A")
    if n != "4":
        d.add_patch(FancyArrowPatch((5, y - 1.95), (5, y - 2.4), arrowstyle="-|>", mutation_scale=12, lw=1.2,
                                    color=INK, shrinkA=0, shrinkB=0))
    y -= 2.45
d.set_title("No calibration: the model is fitted on the trial itself", fontsize=10, pad=10)
header(d, "d", "Decoder: zero-training urCCA", dy=0.062, x=d.get_position().x0 - 0.01)

fig.savefig(ROOT / "docs" / "figures" / "system_overview.png", facecolor="white")
