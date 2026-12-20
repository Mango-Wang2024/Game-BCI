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

fig = plt.figure(figsize=(12.5, 9.2), dpi=200)
gs = fig.add_gridspec(3, 2, height_ratios=[1.25, 0.5, 1.0], width_ratios=[1.0, 1.05], hspace=0.5, wspace=0.14,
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


# ---------------- a  closed loop
a = fig.add_subplot(gs[0, :]); a.set_xlim(0, 16); a.set_ylim(0, 5.2); a.axis("off")
W, H, Y = 2.9, 2.2, 2.6
xs = [0.3, 4.5, 8.7, 12.8]
box(a, xs[0], Y, W, H, "Unity game", "16 flickering\ntargets", NAVY)
box(a, xs[1], Y, W, H, "Player", "looks at\none target", GREY)
box(a, xs[2], Y, W, H, "EEG amplifier", "8 scalp\nelectrodes", GREY)
box(a, xs[3], Y, W, H, "Python decoder", "identifies\nthe target", TEAL)
ym = Y + H / 2
link(a, (xs[0] + W + 0.05, ym), (xs[1] - 0.05, ym), "light")
link(a, (xs[1] + W + 0.05, ym), (xs[2] - 0.05, ym), "brain\nsignal")
link(a, (xs[2] + W + 0.05, ym), (xs[3] - 0.05, ym), "EEG")
# return paths
a.add_patch(FancyArrowPatch((xs[3] + W / 2, Y - 0.05), (xs[0] + W / 2 + 0.5, Y - 0.05), arrowstyle="-|>", mutation_scale=11,
                            lw=1.3, color=TEAL, connectionstyle="bar,fraction=-0.085"))
a.text(8, 0.55, "decoded target: the car drives there", ha="center", fontsize=11.5, color=TEAL)
a.add_patch(FancyArrowPatch((xs[0] + W / 2 - 0.5, Y - 0.05), (xs[3] + W / 2 - 0.5, Y - 0.05), arrowstyle="-|>", mutation_scale=11,
                            lw=1.0, color=NAVY, ls=(0, (4, 2)), connectionstyle="bar,fraction=0.045"))
a.text(8, 1.93, "trial start and stop", ha="center", fontsize=10, color=NAVY)
header(a, "a", "Closed loop: from the screen through the brain back to the game")

# ---------------- b  one trial
b = fig.add_subplot(gs[1, :]); b.set_xlim(0, 16); b.set_ylim(0, 2); b.axis("off")
phases = [("Choose a target", "2D view", 2.4, "#E3E7EC", DARK), ("Targets flicker, eyes stay on target", "8.4 s = 4 code cycles", 6.6, NAVY, "white"),
          ("Decode", "one decision", 1.7, TEAL, "white"), ("Feedback", "car drives to target", 3.4, "#C9E7E1", DARK),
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
    d.add_patch(FancyBboxPatch((0.4, y - 1.9), 9.2, 1.9, boxstyle="round,pad=0.02,rounding_size=0.12", fc="#F3F8F7", ec=TEAL, lw=0.9))
    d.text(1.1, y - 0.95, n, ha="center", va="center", color="white", fontweight="bold", fontsize=10,
           bbox=dict(boxstyle="circle,pad=0.35", fc=TEAL, ec="none"))
    d.text(1.9, y - 0.5, t, va="center", fontsize=10, fontweight="bold", color=DARK)
    d.text(1.9, y - 1.3, s_, va="center", fontsize=8.5, color=DARK, linespacing=1.3)
    if n != "4":
        d.annotate("", (5, y - 2.38), (5, y - 1.95), arrowprops=dict(arrowstyle="-|>", lw=0.9, color=DARK))
    y -= 2.4
d.set_title("No calibration: the model is fitted on the trial itself", fontsize=10, pad=10)
header(d, "d", "Decoder: zero-training urCCA", dy=0.062, x=d.get_position().x0 - 0.01)

fig.savefig(ROOT / "docs" / "figures" / "system_overview.png", facecolor="white")
