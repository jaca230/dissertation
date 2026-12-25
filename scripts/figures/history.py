"""Original schematic comparisons for the history of R_e/mu.

Drawings illustrate particle paths and component roles. Dimensions, counts
and trajectories are schematic. See measurement_history.tex for citations.
"""

import numpy as np
from matplotlib import rc_context
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, Wedge

if __package__:
    from .common import save, style
else:
    from common import save, style

INK, RULE = style.INK, style.RULE
PION, MUON, POSITRON = style.PION, style.MUON, style.POSITRON
EDGE, POS, MU, PHOTON = style.EDGE, POSITRON, MUON, style.PHOTON
CRYSTAL, TRACKER, TARGET = style.CRYSTAL, style.TRACKER, style.TARGET


def pair(name, left, right):
    fig = Figure(figsize=(414 / 72, 140 / 72))
    for i, draw in enumerate((left, right)):
        ax = fig.add_axes(
            [i * 216 / 414, 0, 198 / 414, 1], xlim=(0, 198), ylim=(0, 140)
        )
        ax.axis("off")
        ax.plot([0, 198], [121, 121], color=RULE, lw=0.6)
        draw(ax)
    save(fig, "history/" + name)


def label(ax, x, y, text, color=INK, size=8.5, **kw):
    ax.text(x, y, text, ha="center", va="center", color=color, fontsize=size, **kw)


def heading(ax, text):
    ax.text(1, 128, text, fontsize=9.5, weight="bold")


def block(ax, x, y, w, h, fill=CRYSTAL):
    ax.add_patch(Rectangle((x, y), w, h, fc=fill, ec=EDGE, lw=0.55))


def path(ax, start, end, color):
    ax.annotate(
        "",
        end,
        start,
        arrowprops={
            "arrowstyle": "-|>",
            "lw": 1.3,
            "color": color,
            "mutation_scale": 7,
            "shrinkA": 0,
            "shrinkB": 0,
        },
    )


def callout(ax, xy, text_xy, text):
    ax.annotate(
        text,
        xy,
        text_xy,
        ha="center",
        va="center",
        fontsize=8,
        arrowprops={"arrowstyle": "-", "lw": 0.55, "color": INK, "shrinkB": 0},
    )


def cern(ax):
    # Fazzini et al., PRL 1 (1958), Fig. 1, rotated for left beam entry.
    heading(ax, "(a)  CERN, 1958")
    for x in [14, 42]:
        block(ax, x, 15, 3, 22, TRACKER)
    block(ax, 68, 19, 28, 14, TARGET)
    path(ax, (2, 26), (81, 26), PION)
    label(ax, 30, 35, r"$\pi^+$", PION, 10)
    for y in range(42, 91, 7):
        block(ax, 61, y, 42, 2, TRACKER)
        if y < 89:
            block(ax, 65, y + 2.5, 34, 3.9, style.RULE)
    block(ax, 55, 95, 54, 19)
    label(ax, 82, 104, "NaI")
    path(ax, (82, 26), (82, 95), POS)
    label(ax, 49, 69, r"$e^+$", POS, 11)
    callout(ax, (93, 24), (144, 14), "Stopping counter")
    callout(ax, (101, 71), (151, 76), "Scintillators")
    callout(ax, (99, 59), (151, 50), "Graphite")
    label(ax, 156, 103, "Range telescope", size=8)


def columbia(ax):
    # Impeduglia et al., PRL 1 (1958), Figs. 1–2. Synthetic tracks.
    heading(ax, "(b)  Columbia, 1958")
    block(ax, 4, 13, 190, 100, style.PANEL)
    label(ax, 99, 103, "Hydrogen bubble chamber")
    t = np.linspace(0, 1, 42)
    for y, x in [(76, 80), (38, 72)]:
        ax.plot(10 + (x - 10) * t, y - 5 * (1 - t) ** 2, ".", ms=2.1, color=PION)
        label(ax, 25, y + 6, r"$\pi^+$", PION, 10)
        ax.plot(x, y, "o", ms=3, color=PION)
    ax.plot(80 + 101 * t, 76 + 13 * t - 25 * t**2, ".", ms=2.1, color=POS)
    ax.plot([72, 89], [38, 27], lw=1.5, color=MU)
    ax.plot(89, 27, "o", color=MU, ms=3)
    ax.plot(89 + 90 * t, 27 + 66 * t - 42 * t**2, ".", ms=2.1, color=POS)
    label(ax, 67, 24, r"$\mu^+$", MU, 10)
    for y in (75, 41):
        label(ax, 180, y, r"$e^+$", POS, 10)
    label(ax, 116, 88, "Direct decay", size=8)
    label(ax, 137, 24, "Sequential decay", size=8)


def tina(ax):
    # Počanić et al., arXiv:1407.2865, Fig. 1.
    heading(ax, "(a)  TRIUMF, 1992")
    block(ax, 57, 71, 69, 44)
    label(ax, 91, 98, "TINA\nNaI(Tl)")
    for y in [49, 56, 63]:
        block(ax, 68, y, 47, 1.8, TRACKER)
    for x in [23, 39]:
        block(ax, x, 14, 3, 20, TRACKER)
    block(ax, 83, 17, 16, 14, TARGET)
    path(ax, (4, 24), (91, 24), PION)
    label(ax, 54, 32, r"$\pi^+$", PION, 10)
    for x in (68, 115):
        ax.plot([91, x], [24, 71], color=EDGE, lw=0.6, ls="--")
    path(ax, (91, 24), (96, 79), POS)
    label(ax, 68, 47, r"$e^+$", POS, 10)
    callout(ax, (99, 24), (143, 15), "Target")
    callout(ax, (113, 57), (157, 56), "Tracking\nand trigger")


def bern(ax):
    # Počanić et al., Fig. 2. Longitudinal view through the two BGO walls.
    heading(ax, "(b)  Bern–PSI, 1993")
    for x in [26, 110]:
        for y in range(16, 105, 12):
            if x == 26 and y == 52:
                continue
            block(ax, x, y, 62, 11.5)
    block(ax, 92, 53, 14, 11, TARGET)
    path(ax, (3, 58), (98, 58), PION)
    label(ax, 13, 68, r"$\pi^+$", PION, 10)
    path(ax, (99, 58), (145, 85), POS)
    label(ax, 151, 93, r"$e^+$", POS, 11)
    t = np.linspace(0, 1, 180)
    ax.plot(
        99 - 45 * t, 58 - 26 * t + 1.6 * np.sin(t * 12 * np.pi), color=PHOTON, lw=1.1
    )
    label(ax, 45, 34, r"$\gamma$", PHOTON, 12)
    label(ax, 56, 94, "BGO")
    callout(ax, (99, 53), (99, 6), "Active target")


def pienu(ax):
    # PIENU 2015 Fig. 1 and PIONEER proposal Fig. 25(a).
    heading(ax, "(a)  PIENU at TRIUMF, 2009–2012")
    block(ax, 105, 35, 69, 53)
    label(ax, 141, 62, "NaI(Tl)")
    for y in [19, 90]:
        for x in range(99, 177, 13):
            block(ax, x, y, 12.7, 13, style.CRYSTAL)
    for x in [22, 36, 52, 74, 86, 98]:
        block(ax, x, 46 if x < 86 else 38, 2, 31 if x < 86 else 47, TRACKER)
    block(ax, 60, 50, 7, 23, TARGET)
    path(ax, (2, 61), (63, 61), PION)
    label(ax, 12, 70, r"$\pi^+$", PION, 10)
    path(ax, (64, 61), (123, 78), POS)
    label(ax, 72, 87, r"$e^+$", POS, 10)
    callout(ax, (65, 51), (49, 27), "Target")
    callout(ax, (53, 77), (45, 101), "Tracking")
    callout(ax, (143, 100), (143, 112), "CsI surround")


def pen(ax):
    # Počanić et al., Fig. 3 and PIONEER proposal Fig. 25(b).
    heading(ax, "(b)  PEN at PSI, 2008–2010")
    for start in (20, 200):
        for angle in range(start, start + 140, 14):
            ax.add_patch(
                Wedge(
                    (99, 60),
                    55,
                    angle,
                    angle + 13.6,
                    width=24,
                    fc=CRYSTAL,
                    ec=EDGE,
                    lw=0.55,
                )
            )
    for r in [14, 19, 24]:
        for sign in [-1, 1]:
            block(ax, 70, 60 + sign * r, 58, 1.3, TRACKER)
    block(ax, 94, 55, 10, 10, TARGET)
    block(ax, 62, 53, 3, 14, TRACKER)
    path(ax, (6, 60), (98, 60), PION)
    label(ax, 21, 69, r"$\pi^+$", PION, 10)
    path(ax, (99, 60), (126, 92), POS)
    label(ax, 149, 98, r"$e^+$", POS, 10)
    callout(ax, (102, 57), (166, 54), "Target")
    callout(ax, (128, 25), (167, 18), "CsI array")
    callout(ax, (77, 80), (31, 100), "Tracking")


def pioneer(ax):
    # PIONEER European Strategy update, Fig. 3 and Secs. 3–4.
    heading(ax, "(a)  PIONEER at PSI")
    center = (99, 60)
    for angle in np.arange(-130, 130, 10):
        ax.add_patch(
            Wedge(
                center, 55, angle, angle + 9.8, width=32, fc=CRYSTAL, ec=EDGE, lw=0.55
            )
        )
    # The gas tracker is open upstream, with a rounded downstream cap.
    theta = np.linspace(-np.pi / 2, np.pi / 2, 80)
    xs = np.r_[85, 102 + 13 * np.cos(theta), 85]
    ys = np.r_[47, 60 + 13 * np.sin(theta), 73]
    ax.plot(xs, ys, color=EDGE, lw=2.9, solid_capstyle="butt")
    ax.plot(xs, ys, color=TRACKER, lw=1.8, solid_capstyle="butt")
    for x in range(94, 105, 2):
        block(ax, x, 54, 1.9, 12, TARGET)
    path(ax, (6, 60), center, PION)
    label(ax, 22, 69, r"$\pi^+$", PION, 10)
    path(ax, center, (124, 96), POS)
    label(ax, 151, 101, r"$e^+$", POS, 10)
    callout(ax, (94, 65), (54, 80), "ATAR")
    callout(ax, (86, 47), (42, 31), "Tracker")
    callout(ax, (128, 32), (170, 18), "LYSO\ncrystals")


def target_detail(ax):
    heading(ax, "(b)  Inside the active target")
    for x in range(54, 145, 6):
        block(ax, x, 14, 4.5, 92, TARGET)
    for y, text in [(84, "Direct"), (39, "Sequential")]:
        label(ax, 26, y + 15, text, size=8)
        label(ax, 12, y + 6, r"$\pi^+$", PION, 10)
        path(ax, (4, y), (92, y), PION)
        ax.plot(92, y, "o", ms=4.5, color=PION, zorder=5)
        label(
            ax,
            92,
            y - 11,
            r"$\pi^+$ stop",
            PION,
            size=8,
            bbox={"fc": style.PAPER, "ec": "none", "pad": 0.8},
        )
    path(ax, (92, 84), (187, 104), POS)
    label(ax, 178, 91, r"$e^+$", POS, 10)
    ax.plot([92, 116], [39, 55], color=MU, lw=1.65)
    ax.plot(116, 55, "o", ms=4.5, color=MU, zorder=5)
    path(ax, (116, 55), (187, 25), POS)
    label(ax, 179, 39, r"$e^+$", POS, 10)
    callout(ax, (118, 57), (166, 65), r"$\mu^+$ stop")
    label(ax, 101, 6, "Silicon planes", size=8)


if __name__ == "__main__":
    with rc_context(style.RC):
        pair("discovery", cern, columbia)
        pair("acceptance", tina, bern)
        pair("containment", pienu, pen)
        pair("pioneer", pioneer, target_detail)
