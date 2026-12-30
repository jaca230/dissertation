"""Historical figures and schematic comparisons for the history of R_e/mu.

Drawings illustrate particle paths and component roles. Dimensions, counts
and trajectories are schematic. See measurement_history.tex for citations.
"""

import numpy as np
import matplotlib.patheffects as pe
from matplotlib import rc_context
from matplotlib.figure import Figure
from matplotlib.image import imread
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Rectangle, Wedge

if __package__:
    from .common import ROOT, save, style
else:
    from common import ROOT, save, style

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


def apparatus_rows(name, rows, *, native_size=False):
    """Put each published drawing beside the corresponding event sketch."""
    scans = ROOT / "resources/figures/chapters/01_introduction/history"
    width, height = 460, sum(h + 28 for _, _, _, h in rows)
    fig = Figure(figsize=(width / 72, height / 72))

    def panel(x, y, w, h):
        ax = fig.add_axes([x / width, y / height, w / width, h / height])
        ax.axis("off")
        return ax

    y = height - 14
    for title, source, draw, h in rows:
        fig.text(0, y / height, title, weight="bold", fontsize=10)
        fig.text(226 / width, y / height, "Event interpretation", fontsize=9)
        # No resampling of the journal artwork in the vector PDF.
        original = panel(0, y - h - 10, 210, h)
        original.imshow(imread(scans / f"{source}.png"), interpolation="none")
        if source == "impeduglia1958-fig1":
            columbia_details(original)
        ax = panel(226, y - h - 10, 234, h)
        w_draw, h_draw = (234, h) if native_size else (198, 121)
        ax.set(xlim=(0, w_draw), ylim=(0, h_draw), aspect="equal")
        draw(ax)
        for left, right in [(0, 210), (226, 460)]:
            fig.add_artist(
                Line2D(
                    [left / width, right / width],
                    [(y - 4) / height] * 2,
                    transform=fig.transFigure,
                    color=RULE,
                    lw=0.7,
                )
            )
        y -= h + 28
    save(fig, "history/" + name)


def discovery():
    apparatus_rows("discovery", [
        ("(a)  CERN, 1958", "fazzini1958-fig1", cern, 192),
        ("(b)  Columbia, 1958", "impeduglia1958-fig1", columbia, 232),
    ], native_size=True)


def calorimeter_comparisons():
    apparatus_rows("acceptance", [
        ("(a)  TRIUMF, 1992", "pocanic2014-fig1", tina, 160),
        ("(b)  Bern–PSI, 1993", "pocanic2014-fig2", bern, 165),
    ])
    apparatus_rows("containment", [
        ("(a)  PIENU at TRIUMF, 2009–2012", "pienu2015-fig1", pienu, 158),
        ("(b)  PEN at PSI, 2008–2010", "pocanic2014-fig3", pen, 138),
    ])


def decay_event(ax, entry, stop, pion_label, positron_end, *, mu_stop=None):
    """Draw one incoming pion and its charged daughters, exaggerating the muon range."""
    path(ax, entry, stop, PION)
    label(ax, *pion_label, r"$\pi^+$", PION, 10)
    ax.plot(*stop, "o", ms=3.4, color=PION, zorder=5)
    if mu_stop is not None:
        ax.plot(*zip(stop, mu_stop), color=MU, lw=2, zorder=4)
        ax.plot(*mu_stop, "o", ms=3.4, color=MU, zorder=5)
    path(ax, mu_stop or stop, positron_end, POS)


def cern(ax):
    # Fazzini et al., pp. 247–248. One illustrative graphite thickness.
    block(ax, 2, 63, 29, 66)
    label(ax, 16, 79, "NaI")
    for i in range(8):
        x = 34 + 15 * i
        block(ax, x, 66, 4, 60, TRACKER)
        if i < 7:
            block(ax, x + 5, 64, 9, 64, style.PLANE)
    for x, text in [(36, "12"), (89, "Graphite"), (141, "5")]:
        label(ax, x, 137, text)
    ax.plot([34, 34, 143, 143], [60, 55, 55, 60], color=EDGE, lw=0.7)
    label(ax, 73, 45, "Electron telescope")
    block(ax, 154, 74, 61, 45, TARGET)
    label(ax, 187, 62, "Stopping counter 3", size=8)
    decay_event(ax, (169, 183), (169, 108), (159, 165), (13, 115))
    decay_event(ax, (203, 183), (203, 94), (215, 165), (86, 76), mu_stop=(183, 84))
    label(ax, 181, 96, r"$\mu^+$", MU, 11)
    callout(ax, (13, 116), (45, 164), r"Direct $e^+$ reaches NaI")
    callout(ax, (86, 76), (148, 17), r"$e^+$ from $\mu^+$ decay stops in graphite")


def columbia_details(ax):
    """Enlarge the two circles in Impeduglia et al., Fig. 1, without retracing tracks."""
    # Coordinates refer to the original 1850 x 2355 scan, measured from top left.
    scan = ax.images[0].get_array()
    for letter, center, left, color, title in [
        ("A", (422, 2112), 25, POS, "Direct decay"),
        ("B", (1504, 1758), 948, MU, "Sequential decay"),
    ]:
        x, y = center
        ax.add_patch(Circle(center, 121, fill=False, ec=color, lw=1.35))
        ax.text(x + 160, y + 118, letter, color=color, ha="center", va="center",
                weight="bold", fontsize=9, bbox=dict(fc="white", ec="none", pad=.6))
        # Preserve the aspect ratio of the archival detail in each inset.
        detail = ax.inset_axes([left/1850, 1-685/2355, 875/1850, 660/2355])
        detail.imshow(scan, interpolation="none")
        detail.set(xlim=(x-175, x+175), ylim=(y+132, y-132), xticks=[], yticks=[])
        for spine in detail.spines.values():
            spine.set_color(color)
            spine.set_linewidth(1)
        detail.text(.5, .96, f"{letter}  {title}", ha="center", va="top",
                    transform=detail.transAxes, color=color, weight="bold",
                    fontsize=7.1, bbox=dict(fc="white", ec="none", pad=1))
        if letter == "A":
            anchor, text = (430, 2123), r"$\pi^+$ stop"
        else:
            anchor, text = (1485, 1748), r"Short $\mu^+$ track"
        pointer = detail.annotate(
            text, anchor, (.5, .10), textcoords="axes fraction",
            ha="center", va="center", color=color, fontsize=8,
            bbox=dict(fc="white", ec="none", pad=1),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=1, shrinkB=2,
                            relpos=(.15 if letter == "B" else .5, 1)))
        pointer.arrow_patch.set_path_effects([pe.withStroke(linewidth=2.4, foreground="white")])


def columbia(ax):
    # Impeduglia et al., p. 250. These are topologies, not traced tracks.
    for y, direct in [(132, True), (14, False)]:
        block(ax, 0, y, 233, 95, style.PANEL)
        ax.text(
            9,
            y + 79,
            "A   Direct" if direct else "B   Sequential",
            fontsize=9,
            weight="bold",
            va="center",
        )
        t = np.linspace(0, 1, 45)
        ax.plot(10 + 72 * t, y + 44 - 8 * (1 - t) ** 2, ".", ms=2.3, color=PION)
        label(ax, 33, y + 54, r"$\pi^+$", PION, 11)
        ax.plot(82, y + 44, "o", ms=4, color=PION)
        label(ax, 82, y + 57, r"$\pi^+$ stop", PION)
        if direct:
            ax.plot(82 + 136 * t, y + 44 + 35 * t - 15 * t**2, ".", ms=2.3, color=POS)
            label(ax, 205, y + 76, r"$e^+$", POS, 11)
            label(ax, 117, y + 15, "Positron begins at the pion stop")
        else:
            ax.plot([82, 112], [y + 44, y + 25], color=MU, lw=1.8)
            ax.plot(112, y + 25, "o", ms=4, color=MU)
            label(ax, 94, y + 11, r"$\mu^+$ stop", MU)
            ax.plot(112 + 106 * t, y + 25 + 84 * t - 53 * t**2, ".", ms=2.3, color=POS)
            label(ax, 205, y + 71, r"$e^+$", POS, 11)
            callout(ax, (96, y + 35), (160, y + 79), "Muon track")


def tina(ax):
    # Počanić et al., arXiv:1407.2865, Fig. 1.
    block(ax, 3, 17, 47, 87)
    label(ax, 26, 27, "TINA")
    for x in (54, 59, 64):
        block(ax, x, 36, 2, 49, TRACKER)
    for x in (78, 88):
        block(ax, x, 31, 3, 59, TRACKER)
    for y in (70, 82):
        block(ax, 118, y, 26, 2, TRACKER)
    block(ax, 120, 46, 22, 19, TARGET)
    for y, edge in [(36, 48), (85, 63)]:
        ax.plot([120, 55], [edge, y], color=EDGE, lw=0.6, ls="--")
    decay_event(ax, (125, 117), (125, 59), (116, 106), (21, 74))
    decay_event(ax, (138, 117), (138, 54), (147, 106), (32, 41), mu_stop=(130, 49))
    label(ax, 26, 87, r"Direct $e^+$", POS)
    label(ax, 27, 54, r"$e^+$ from $\mu^+$", POS)
    label(ax, 131, 38, r"$\mu^+$", MU, 10)
    callout(ax, (142, 55), (168, 55), "Target")
    callout(ax, (60, 36), (65, 14), "Trigger")
    callout(ax, (89, 90), (72, 106), "Wire chambers")


def bern(ax):
    # Počanić et al., Fig. 2. Longitudinal view through the two BGO walls.
    for x in [26, 110]:
        for y in range(16, 105, 12):
            if x == 26 and y == 52:
                continue
            block(ax, x, y, 62, 11.5)
    block(ax, 92, 53, 14, 11, TARGET)
    decay_event(ax, (3, 62), (98, 62), (13, 70), (147, 87))
    decay_event(ax, (3, 56), (97, 56), (13, 47), (137, 33), mu_stop=(103, 54))
    label(ax, 143, 106, r"Direct $e^+$", POS)
    label(ax, 140, 23, r"$e^+$ from $\mu^+$", POS)
    label(ax, 95, 39, r"$\mu^+$", MU, 10)
    t = np.linspace(0, 1, 180)
    ax.plot(
        103 - 49 * t, 54 - 21 * t + 1.6 * np.sin(t * 12 * np.pi), color=PHOTON, lw=1.1
    )
    label(ax, 44, 34, r"$\gamma$", PHOTON, 12)
    label(ax, 56, 94, "BGO")
    callout(ax, (105, 53), (105, 6), "Active target")


def pienu(ax):
    # PIENU 2015 Fig. 1 and PIONEER proposal Fig. 25(a).
    block(ax, 105, 35, 69, 53)
    label(ax, 141, 62, "NaI(Tl)")
    for y in [18, 25, 90, 97]:
        for x in (104, 140):
            block(ax, x, y, 35, 6.5)
    for x in [22, 36, 52, 74, 86, 98]:
        block(ax, x, 46 if x < 86 else 38, 2, 31 if x < 86 else 47, TRACKER)
    block(ax, 59, 50, 10, 23, TARGET)
    decay_event(ax, (2, 67), (63, 67), (12, 76), (123, 78))
    decay_event(ax, (2, 58), (62, 58), (12, 49), (125, 46), mu_stop=(67, 53))
    label(ax, 82, 89, r"Direct $e^+$", POS)
    label(ax, 84, 30, r"$e^+$ from $\mu^+$", POS)
    label(ax, 64, 44, r"$\mu^+$", MU, 10)
    for end in [(135, 95), (146, 84), (139, 73)]:
        path(ax, (123, 78), end, POS)
    callout(ax, (59, 51), (42, 27), "Target")
    callout(ax, (53, 77), (45, 101), "Tracking")
    callout(ax, (148, 103), (148, 112), "CsI surround")


def pen(ax):
    # Počanić et al., Fig. 3 and PIONEER proposal Fig. 25(b).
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
    block(ax, 93, 53, 13, 14, TARGET)
    block(ax, 62, 53, 3, 14, TRACKER)
    decay_event(ax, (6, 64), (98, 64), (21, 73), (126, 92))
    decay_event(ax, (6, 58), (97, 58), (21, 49), (132, 32), mu_stop=(103, 55))
    label(ax, 92, 51, r"$\mu^+$", MU, 10)
    for end in [(135, 101), (132, 115), (155, 104)]:
        path(ax, (126, 92), end, POS)
    label(ax, 172, 88, r"Direct $e^+$", POS)
    label(ax, 171, 35, r"$e^+$ from $\mu^+$", POS)
    callout(ax, (106, 61), (166, 61), "Target")
    callout(ax, (128, 25), (167, 18), "CsI array")
    callout(ax, (71, 84), (31, 100), "Tracking")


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
    decay_event(ax, (6, 64), (99, 64), (22, 73), (124, 96))
    decay_event(ax, (6, 58), (97, 58), (22, 49), (129, 36), mu_stop=(103, 55))
    label(ax, 166, 101, r"Direct $e^+$", POS)
    label(ax, 175, 44, "$e^+$ from\n$\\mu^+$ decay", POS)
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


def cobalt_parity():
    """Wu et al., Phys. Rev. 105, 1413 (1957), Figs. 1 and 2."""
    fig = Figure(figsize=(460 / 72, 248 / 72))
    scan = ROOT / "resources/figures/chapters/01_introduction/history/wu1957-fig1.png"
    original = fig.add_axes([0, 0, 158 / 460, 219 / 248])
    original.imshow(imread(scan), cmap="gray", interpolation="none")
    original.axis("off")
    fig.text(0.01, 0.94, "Wu et al. (1957)", fontsize=10, weight="bold")
    fig.text(
        0.39,
        0.94,
        "Reverse the spin, keep the detector fixed",
        fontsize=10,
        weight="bold",
    )
    ax = fig.add_axes(
        [170 / 460, 0, 290 / 460, 226 / 248], xlim=(0, 290), ylim=(0, 226)
    )
    ax.axis("off")
    ax.plot([145, 145], [42, 215], color=RULE, lw=0.6)
    for x, sign in [(72, 1), (218, -1)]:
        label(
            ax, x, 207, "Spin up" if sign == 1 else "Spin down", MU, 10, weight="bold"
        )
        block(ax, x - 55, 168, 110, 19)
        label(ax, x, 177, "Electron counter")
        block(ax, x - 35, 103, 70, 14, style.PANEL)
        label(ax, x, 110, r"$^{60}$Co source")
        path(ax, (x - 47, 110 - 23 * sign), (x - 47, 110 + 23 * sign), MU)
        label(ax, x - 48, 75, "Spin", MU)
        start = 103 if sign == 1 else 117
        path(ax, (x, start), (x, start - 50 * sign), POS)
        label(ax, x + 16, start - 25 * sign, r"$e^-$", POS, 11)
        label(ax, x, 33, "Fewer counts" if sign == 1 else "More counts", weight="bold")
    label(ax, 145, 10, "Blue arrows show the preferred electron direction.", POS)
    save(fig, "history/cobalt_parity")


def cobalt_spin():
    """Allowed beta decay from the maximal Co spin projection."""
    fig = Figure(figsize=(460 / 72, 91 / 72))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 460), ylim=(0, 91))
    ax.axis("off")
    ax.vlines([194, 327], 4, 88, color=RULE, lw=0.6)
    label(ax, 97, 82, r"Spin along the $^{60}$Co axis", size=10, weight="bold")
    for x, particle, spin in [
        (19, r"$^{60}$Co", r"$5\hbar$"),
        (74, r"$^{60}$Ni$^*$", r"$4\hbar$"),
        (122, r"$e^-$", r"$\hbar/2$"),
        (169, r"$\bar\nu_e$", r"$\hbar/2$"),
    ]:
        label(ax, x, 61, particle, size=10)
        path(ax, (x, 22), (x, 48), MU)
        label(ax, x, 9, spin, MU, 10)
    for x, symbol in [(46, "="), (98, "+"), (146, "+")]:
        label(ax, x, 35, symbol, size=12)
    for x, sign, title, relation in [
        (261, -1, "Favored by $V-A$", "Negative helicity"),
        (394, 1, "Less likely", "Positive helicity"),
    ]:
        label(ax, x, 82, title, size=10, weight="bold")
        label(ax, x - 29, 61, "Electron spin", MU)
        label(ax, x + 29, 61, "Momentum", POS)
        path(ax, (x - 29, 22), (x - 29, 48), MU)
        path(ax, (x + 29, 35 - sign * 13), (x + 29, 35 + sign * 13), POS)
        label(ax, x, 9, relation, size=9)
    save(fig, "history/cobalt_spin")


def early_searches():
    scans = ROOT / "resources/figures/chapters/01_introduction/history"
    fig = Figure(figsize=(460 / 72, 498 / 72))

    def panel(x, y, w, h):
        ax = fig.add_axes(
            [x / 460, y / 498, w / 460, h / 498], xlim=(0, w), ylim=(0, h)
        )
        ax.axis("off")
        return ax

    for top, h, name, title, subtitle in [
        (
            486,
            146,
            "nevis1955",
            "Lokanathan & Steinberger (1955)",
            "Selection by positron range",
        ),
        (
            305,
            293,
            "chicago1957",
            "Anderson & Lattes (1957)",
            "Selection by positron momentum",
        ),
    ]:
        fig.text(0, top / 498, title, weight="bold", fontsize=9.5)
        fig.text(212 / 460, top / 498, subtitle, fontsize=10, weight="bold")
        fig.add_artist(
            Line2D(
                [0, 1],
                [(top - 5) / 498] * 2,
                transform=fig.transFigure,
                color=RULE,
                lw=0.7,
            )
        )
        original = panel(0, top - h - 10, 197, h)
        original.autoscale()
        original.imshow(
            imread(scans / (name + ".png")), interpolation="none", cmap="gray"
        )
    ax = panel(212, 330, 248, 146)
    for y in [105, 43]:
        for x in (16, 44, 72, 100):
            block(ax, x, y - 14, 4, 28, TRACKER)
            block(ax, x + 6, y - 14, 17, 28, style.PLANE)
        block(ax, 179, y - 10, 27, 20, TARGET)
        path(ax, (177, y + 26), (193, y), PION)
    path(ax, (193, 105), (5, 105), POS)
    path(ax, (193, 43), (80, 43), POS)
    for y in [105, 43]:
        ax.plot(193, y, "o", ms=3, color=PION)
    label(ax, 69, 132, "Counters and absorbers")
    label(ax, 218, 127, r"$\pi^+$ beam", PION)
    label(ax, 204, 84, "Pion stop")
    label(ax, 111, 80, r"Direct $e^+$ reaches last counter", POS)
    label(ax, 119, 13, r"Lower-energy $e^+$ stops in absorber", POS)
    ax = panel(212, 2, 248, 293)
    label(ax, 124, 279, "Side view of the incoming pion beam", size=9.5)
    for y in [188, 251]:
        block(ax, 39, y, 160, 18, style.PLANE)
        label(ax, 119, y + 9, "Magnet pole")
    block(ax, 99, 220, 17, 15, TARGET)
    block(ax, 156, 215, 45, 5, TRACKER)
    block(ax, 156, 235, 45, 5, TRACKER)
    path(ax, (241, 227), (108, 227), PION)
    label(ax, 224, 242, r"$\pi^+$", PION)
    label(ax, 54, 227, "Stop in counter 4")
    label(ax, 124, 168, "Positron paths viewed along the field", size=9.5)
    # Projected half-turn from a common point in a uniform axial field.
    for radius, col in [(54, POS), (30, MU)]:
        t = np.linspace(0, np.pi, 121)
        x = 76 + radius * (1 - np.cos(t))
        y = 59 + radius * np.sin(t)
        ax.plot(x, y, c=col, lw=1.6)
        path(ax, (x[54], y[54]), (x[64], y[64]), col)
    block(ax, 173, 44, 22, 15, TRACKER)
    ax.plot(76, 59, "o", ms=5, color=PION)
    label(ax, 49, 49, r"$\pi^+$ stop", PION)
    label(ax, 132, 129, "Higher momentum positron", POS)
    label(ax, 114, 28, "Lower momentum", MU)
    label(ax, 198, 35, "Counter 5 or 6")
    label(ax, 124, 9, "Only the selected orbit reaches a counter.")
    save(fig, "history/early_searches")


def early_results():
    """Values in units of 10^-4. Sources are cited in fig:remu-early."""
    fig = Figure(figsize=(6.35, 2.43))
    ax = fig.add_axes([0.352, 0.23, 0.46, 0.65])
    ax.set(xlim=(-1.4, 1.8), ylim=(-0.55, 4.6), xticks=np.arange(-1, 1.6, 0.5))
    ax.set_yticks(
        range(4, -1, -1),
        [
            "1955   Lokanathan & Steinberger",
            "1957   Anderson & Lattes",
            "1958   CERN",
            "1958   Columbia",
            "1959   CERN",
        ],
    )
    ax.set_xlabel(r"Electronic / muonic decay ratio  ($10^{-4}$)")
    ax.spines[["left", "right", "top"]].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=7, labelsize=8.7)
    ax.tick_params(axis="x", labelsize=8)
    ax.grid(False)
    ax.axvline(0, color=RULE, lw=0.9)
    ax.axvline(1.28, color=MU, lw=1.1)
    ax.text(1.28, 4.83, "Axial prediction  1.28", ha="center", color=MU, fontsize=9)
    # Impeduglia et al. quote six events in 65,000 stops and 40% uncertainty.
    columbia = 6 / 65000 * 1e4
    for y, val, err in [(4, -0.3, 0.9), (1, columbia, 0.4 * columbia), (0, 1.22, 0.30)]:
        ax.errorbar(val, y, xerr=err, fmt="o", capsize=3, color=POS, ms=4)
        ax.text(
            1.91,
            y,
            f"{val:.2f} ± {err:.2f}".replace("-", "−"),
            va="center",
            color=POS,
            fontsize=9,
        )
    for y, bound, sign in [(3, 0.21, -1), (2, 0.4, 1)]:
        ax.vlines(bound, y - 0.17, y + 0.17, color=PION, lw=1.3)
        path(ax, (bound, y), (max(0, bound + sign * 0.53), y), PION)
        ax.text(
            1.91,
            y,
            f"{'<' if sign < 0 else '>'} {bound:.2f}",
            va="center",
            color=PION,
            fontsize=9,
        )
    save(fig, "history/early_results")


if __name__ == "__main__":
    with rc_context(style.RC):
        cobalt_parity()
        cobalt_spin()
        early_searches()
        early_results()
        discovery()
        calorimeter_comparisons()
        pair("pioneer", pioneer, target_detail)
