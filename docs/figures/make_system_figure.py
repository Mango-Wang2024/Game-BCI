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

NAVY, TEAL, VIOLET, GREY, DARK = "#27496D", "#1B9E8A", "#8E7CC3", "#A9B4C2", "#222222"
plt.rcParams.update({"font.size": 9.5, "font.family": ["Liberation Sans", "DejaVu Sans"], "axes.linewidth": 0.6})
ROOT = Path(__file__).resolve().parents[2]
codes = json.load(open(ROOT / "Assets" / "Resources" / "cvep_codes_unity.json"))
V = np.array([codes[f"code{k}"] for k in codes["subset"]])

fig = plt.figure(figsize=(12.5, 11.4), dpi=200)
gs = fig.add_gridspec(3, 2, height_ratios=[1.75, 0.5, 1.15], width_ratios=[1.0, 1.05], hspace=0.42, wspace=0.14,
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
a = fig.add_subplot(gs[0, :]); a.set_xlim(0, 16); a.set_ylim(-0.8, 6.5); a.axis("off")
INK = "#1F2A3C"


def node(x, y, w, h, title, lines):
    a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1", fc="white", ec=INK, lw=1.4))
    a.text(x + w / 2, y + h - 0.5, title, ha="center", va="center", fontsize=13, fontweight="bold", color=INK)
    for k, line in enumerate(lines):
        a.text(x + w / 2, y + h - 1.1 - 0.45 * k, line, ha="center", va="center", fontsize=10.5, color="#333C4A")


def arrow(p0, p1, text, ty):
    a.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=16, lw=1.6, color=NAVY, shrinkA=0, shrinkB=0))
    a.text((p0[0] + p1[0]) / 2, ty, text, ha="center", va="center", fontsize=10.5, color=NAVY)


MID = "#7A8798"


def route(points, color):
    xs, ys = zip(*points[:-1])
    a.plot(xs, ys, color=color, lw=1.6, solid_capstyle="round", solid_joinstyle="round")
    a.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>", mutation_scale=16, lw=1.6, color=color,
                                shrinkA=0, shrinkB=0))


def label(x, y, text, color, ha="center"):
    a.text(x, y, text, ha=ha, va="center", fontsize=10.5, color=color)


H, TOP, BOT = 2.0, 4.1, 0.9
node(0.3, TOP, 3.6, H, "EEG headset", ["OpenBCI Cyton", "8 channels"])
node(6.2, TOP, 3.6, H, "Decoder", ["zero-training urCCA", "one decision per trial"])
node(12.1, TOP, 3.6, H, "Unity game", ["16 flickering targets", "car drives to decoded target"])
node(6.2, BOT, 3.6, H, "Model training", ["calibrated rCCA", "person-specific model"])
node(12.1, BOT, 3.6, H, "Lab Recorder", ["EEG and trial labels", "saved to one file"])
# online decoding
route([(3.9, 5.1), (6.2, 5.1)], NAVY); label(5.05, 5.4, "EEG", NAVY)
route([(12.1, 5.5), (9.8, 5.5)], NAVY); label(10.95, 5.8, "trial markers", NAVY)
route([(9.8, 4.7), (12.1, 4.7)], NAVY); label(10.95, 4.4, "decoded target", NAVY)
# optional recording and calibrated mode
route([(13.9, TOP), (13.9, BOT + H)], MID); label(14.1, 3.5, "trial labels", MID, "left")
route([(2.1, TOP), (2.1, 0.3), (13.9, 0.3), (13.9, BOT)], MID); label(2.3, 3.5, "EEG", MID, "left")
route([(12.1, 1.9), (9.8, 1.9)], MID); label(10.95, 2.2, "recording", MID)
route([(8.0, BOT + H), (8.0, TOP)], MID); label(8.2, 3.5, "trained model", MID, "left")
# legend
for x, col, lab in [(3.6, NAVY, "online decoding"), (7.6, MID, "optional: recording and calibrated mode")]:
    a.plot([x, x + 0.8], [-0.45, -0.45], color=col, lw=1.8)
    a.text(x + 1.0, -0.45, lab, va="center", fontsize=10, color="#333C4A")
header(a, "a", "Closed-loop architecture")

# ---------------- b  one trial
b = fig.add_subplot(gs[1, :]); b.set_xlim(0, 16); b.set_ylim(0, 2); b.axis("off")
phases = [("Choose a target", "2D view", 2.4, "#E3E7EC", DARK), ("Targets flicker, eyes stay on target", "8.4 s = 4 code cycles", 6.6, NAVY, "white"),
          ("Decode", "one decision", 1.7, "#5B7591", "white"), ("Feedback", "car drives to target", 3.4, "#E3E7EC", DARK),
          ("Rest", "blink", 1.3, "#E3E7EC", DARK)]
x = 0.3
for name, sub, w, col, tc in phases:
    b.add_patch(Rectangle((x, 0.55), w - 0.06, 1.0, fc=col, ec="white", lw=1))
    b.text(x + w / 2, 1.2, name, ha="center", va="center", fontsize=10, fontweight="bold", color=tc)
    b.text(x + w / 2, 0.85, sub, ha="center", va="center", fontsize=8.5, color=tc)
    x += w
b.annotate("", (15.7, 0.3), (0.3, 0.3), arrowprops=dict(arrowstyle="-|>", lw=0.8, color=DARK))
b.text(8, 0.02, "One trial = one selection. A session is a sequence of trials (16 in the demo).", ha="center", fontsize=9, color=DARK)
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
steps = [("1", "EEG of this trial", "8 channels × 8.4 s"),
         ("2", "For each of the 16 codes", "fit the model that best explains the EEG"),
         ("3", "Correlation per code", "how well does each code explain the EEG?"),
         ("4", "Decision", "highest correlation = selected target")]
y = 9.7
for n, t, s_ in steps:
    d.add_patch(FancyBboxPatch((0.4, y - 1.9), 9.2, 1.9, boxstyle="round,pad=0.02,rounding_size=0.12", fc="white", ec=INK, lw=1.0))
    d.text(1.1, y - 0.95, n, ha="center", va="center", color="white", fontweight="bold", fontsize=10,
           bbox=dict(boxstyle="circle,pad=0.35", fc=NAVY, ec="none"))
    d.text(1.9, y - 0.5, t, va="center", fontsize=10, fontweight="bold", color=DARK)
    d.text(1.9, y - 1.3, s_, va="center", fontsize=8.5, color=DARK, linespacing=1.3)
    if n != "4":
        d.annotate("", (5, y - 2.38), (5, y - 1.95), arrowprops=dict(arrowstyle="-|>", lw=0.9, color=DARK))
    y -= 2.4
d.set_title("No calibration: the model is fitted on the trial itself", fontsize=10, pad=10)
header(d, "d", "Decoder: zero-training urCCA", dy=0.062, x=d.get_position().x0 - 0.01)

fig.savefig(ROOT / "docs" / "figures" / "system_overview.png", facecolor="white")
