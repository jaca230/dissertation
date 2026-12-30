"""Analytical examples for Clocking and Timing Fundamentals. All coordinates in points."""

import matplotlib as mpl
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Circle, Rectangle

if __package__:
    from .common import save
    from .common import style as s
else:
    from common import save
    from common import style as s

B, O, P, G, I = s.BLUE, s.ORANGE, s.PURPLE, s.GOLD, s.INK
pi = np.pi


class Drawing:
    def __init__(self, h, *, parent=None, top=0):
        self.fig = parent.fig if parent else Figure(figsize=(460 / 72, h / 72))
        height = parent.ax.get_ylim()[0] if parent else h
        self.ax = self.fig.add_axes(
            [0, 1 - (top + h) / height, 1, h / height], xlim=(0, 460), ylim=(h, 0)
        )
        self.ax.axis("off")

    def label(self, x, y, t, c=I, z=9, a="center"):
        self.ax.text(x, y, t, color=c, fontsize=z, ha=a, va="center")

    def wire(self, *pts, c=I, w=1):
        self.ax.plot(*zip(*pts), color=c, lw=w)

    def arrow(self, *pts, c=B):
        if len(pts) > 2:
            self.wire(*pts[:-1], c=c)
        self.ax.annotate(
            "",
            pts[-1],
            pts[-2],
            arrowprops={
                "arrowstyle": "-|>",
                "lw": 1,
                "color": c,
                "shrinkA": 0,
                "shrinkB": 0,
                "mutation_scale": 9,
            },
        )

    def box(self, x, y, w, h, t, c=s.PANEL, z=9):
        self.ax.add_patch(
            Rectangle((x - w / 2, y - h / 2), w, h, ec=s.RULE, fc=c, lw=0.65)
        )
        self.label(x, y, t, z=z)

    def dot(self, x, y):
        self.ax.add_patch(Circle((x, y), 1.7, color=I, zorder=4))

    def part(self, x, y, X, Y, k, c=I):
        # Rotate a two-terminal symbol onto its branch.
        l = np.hypot(X - x, Y - y)

        def p(u, v=0):
            return (
                (X + x) / 2 + ((X - x) * u - (Y - y) * v) / l,
                (Y + y) / 2 + ((Y - y) * u + (X - x) * v) / l,
            )

        r = {"C": 2, "R": 10, "L": 10, "V": 9, "A": 10, "D": 6}[k]
        self.wire((x, y), p(-r), c=c)
        self.wire(p(r), (X, Y), c=c)
        if k == "C":
            for u in (-2, 2):
                self.wire(p(u, -7), p(u, 7), c=c)
        elif k == "R":
            self.wire(
                p(-10), *[p(2 * i, 3 * (-1) ** i) for i in range(-4, 5)], p(10), c=c
            )
        elif k == "L":
            t = np.linspace(0, 4 * pi, 101)
            self.wire(*[p(5 * a / pi - 10, -5 * abs(np.sin(a))) for a in t], c=c)
        elif k == "V":
            self.ax.add_patch(Circle(p(0), 9, fill=False, ec=c))
            for u, t in [(-4, "+"), (4, "−")]:
                self.label(*p(u), t, c, 8)
        elif k == "A":
            self.wire(p(-10), p(0, 7), p(10), p(0, -7), p(-10))
            self.arrow(p(-5), p(5), c=c)
        else:  # varactor cathode at first terminal
            for u in (-6, -3):
                self.wire(p(u, -6), p(u, 6), c=c)
            self.wire(p(-3), p(6, 6), p(6, -6), p(-3), c=c)

    def ground(self, x, y):
        for i in range(3):
            self.wire((x - 6 + 2 * i, y + i * 2), (x + 6 - 2 * i, y + i * 2))

    def npn(self, x, y):
        self.wire((x - 18, y - 12), (x - 18, y + 12), w=2)
        self.wire((x - 18, y - 5), (x, y - 20))
        self.arrow((x - 18, y + 5), (x, y + 20), c=I)

    def finish(self, name):
        save(self.fig, "clocking/" + name)


def badge(d, x, y, t, c=B):
    d.ax.add_patch(Circle((x, y), 8, facecolor=s.PAPER, edgecolor=c))
    d.label(x, y, t, c, 9)


def plot_area(d, x, y, w, h):
    height = d.ax.get_ylim()[0]
    ax = d.fig.add_axes([x / 460, 1 - (y + h) / height, w / 460, h / height])
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=2)
    ax.grid(axis="y")
    return ax


def passive():
    d = Drawing(195)
    d.label(230, 9, "One cycle after a charged capacitor is connected to a coil", B, 10)
    for j in range(4):
        x = 26 + j * 115
        badge(d, x - 10, 32, "ABCD"[j])
        d.label(x + 35, 32, f"{90 * j}°")
        d.part(x, 53, x, 112, "C", B)
        d.part(x + 57, 53, x + 57, 112, "L", O)
        for y in (53, 112):
            d.wire((x, y), (x + 57, y))
        d.ground(x + 29, 112)
        d.label(x - 15, 82, "$C$", B, 10)
        d.label(x + 71, 82, "$L$", O, 10)
        if j % 2:
            sign = 1 if j == 1 else -1
            for dx, di, c in [(12, sign, B), (44, -sign, O)]:
                d.arrow((x + dx, 82 + di * 15), (x + dx, 82 - di * 15), c=c)
            d.label(x + 28, 82, "$I_L$", O)
            d.label(x - 14, 64, "$I_C$", B)
        else:
            for y, t in zip([68, 96], ["+Q", "−Q"] if not j else ["−Q", "+Q"]):
                d.label(x + 14, y, t, B)
            d.label(x + 35, 82, "$I_L=0$", O)
        d.label(x + 29, 135, ["$V=+1$ V", "$V=0$ V", "$V=-1$ V", "$V=0$ V"][j], B)
        d.label(
            x + 29, 151, r"$I_L =$ " + ["0 mA", "+31.6 mA", "0 mA", "−31.6 mA"][j], O
        )
        d.label(x + 29, 170, ["Electric field", "Magnetic field"][j % 2], (B, O)[j % 2])
    d.label(
        230,
        188,
        "V measures the top wire relative to ground. Coil current is positive downwards.",
        z=8.5,
    )
    d.finish("exchange")

    x = np.linspace(0, 360, 721)
    v = np.cos(np.deg2rad(x))
    i = np.sin(np.deg2rad(x))
    traces(
        "cycle",
        [
            ("Voltage $V$ (V)", v, B),
            ("Coil $I_L$ (mA)", 1000 * np.sqrt(1e-6 / 1e-3) * i, O),
            ("Electric $U_C$ (µJ)", 0.5 * v * v, B),
            ("Magnetic $U_L$ (µJ)", 0.5 * i * i, O),
            ("Total energy (µJ)", np.full_like(x, 0.5), I),
        ],
        x,
        "Energy exchange     •     1 µF capacitor and 1 mH coil",
        41,
    )

    d = Drawing(251)
    for j, (title, col) in enumerate(
        [("Ideal LC", B), ("Loss to heat", O), ("Loss replaced", P)]
    ):
        x = 153 * j
        d.label(x + 76, 10, title, col, 10)
        for y in [34, 105]:
            d.wire((x + 23, y), (x + 65 + 32 * j, y))
        for k, (symbol, label) in enumerate(
            [("C", "C"), ("L", "L"), ("R", "R"), ("A", "Drive")][: 2 + j]
        ):
            xx = x + [23, 65, 97, 129][k]
            d.part(xx, 34, xx, 105, symbol, [B, O, I, P][k])
            d.label(xx, 24, label, [B, O, I, P][k])
            if k == 3:
                d.label(xx + 12, 69, "$I_d$", P, 8)
        d.ground(x + 41, 105)
        d.label(x + 10, 45, "$V$")
        t = np.linspace(0, 6, 801)
        a = plot_area(d, x + 29, 137, 116, 68)
        a.set(xlim=(0, 6), ylim=(-1.1, 1.1), xticks=[0, 2, 4, 6], yticks=[-1, 0, 1])
        b = 1 / (4 * pi) if j == 1 else 0  # amplitude falls by 1/e in two ideal periods
        wd = np.sqrt(1 - b * b)
        phase = 2 * pi * t
        a.plot(
            t,
            np.exp(-b * phase) * (np.cos(wd * phase) - b / wd * np.sin(wd * phase)),
            color=col,
        )
        d.label(x + 83, 124, "Relative voltage", col)
    d.label(230, 234, "Elapsed time in ideal LC periods")
    d.finish("loss")


def traces(name, rows, x, heading, spacing, top=45, d=None):
    if d is None:
        d = Drawing(top + spacing * len(rows) + 27)
    d.label(230, top - 34, heading, I, 10)
    for k, (title, y, c) in enumerate(rows):
        a = plot_area(d, 137, top + k * spacing, 308, spacing - 14)
        a.set(xlim=(0, 360), xticks=range(0, 361, 90))
        a.grid(axis="x")
        a.tick_params(labelbottom=k == len(rows) - 1)
        a.margins(y=0.13)
        a.plot(x, y, color=c)
        idx = np.arange(4) * (len(x) - 1) // 4
        a.scatter(x[idx], y[idx], s=17, color=c, zorder=4, edgecolor="white", lw=0.45)
        d.label(48, top + k * spacing + (spacing - 14) / 2, title, c, 8.8)
        if k == 0:
            for j in range(4):
                badge(d, 137 + j * 77, top - 13, "ABCD"[j])
        if k == len(rows) - 1:
            a.set_xlabel("Phase (degrees)", labelpad=1)
    d.finish(name)


def junction(reverse):
    """Abrupt junction, uniform doping on each side, depletion approximation."""
    d = Drawing(222)
    cases = (
        [("Small reverse bias", 1.2), ("Large reverse bias", 2.4)]
        if reverse
        else [("No external bias", 1), ("Forward bias", 0.4)]
    )
    for j, (title, barrier) in enumerate(cases):
        # Horizontal coordinate starts in n material. In the transistor the
        # emitter is more strongly doped, so less depletion extends into it.
        fraction = 0.5 if reverse else 0.2
        w = 68 * np.sqrt(barrier)
        x = 115 + 230 * j
        l = x - fraction * w
        r = l + w
        d.label(x, 10, title, P, 10)
        d.box(x - 52, 55, 104, 36, "", s.CRYSTAL)
        d.box(x + 52, 55, 104, 36, "", s.TARGET)
        d.box((l + r) / 2, 55, w, 36, "", s.TRACKER)
        d.label(x - 78, 55, "n  (+)" if reverse else "Emitter  n⁺", B, 8.3)
        d.label(x + 79, 55, "p  (−)" if reverse else "Base  p", O, 8.3)
        for u, t in [(l, "+"), (r, "−")]:
            d.wire((u, 28), (u, 73), c=s.EDGE, w=0.6)
            d.label((x + u) / 2, 48, t, P, 10)
        d.wire((l, 29), (r, 29), c=s.EDGE)
        d.label((l + r) / 2, 22, "$W$", P)
        d.arrow((l + 2, 63), (r - 2, 63), c=P)
        # Potential and electron energy have opposite signs. Width and
        # potential drop come from the same space charge.
        u = np.linspace(x - 104, x + 104, 501)
        step = np.where(
            u < x,
            fraction * np.clip((u - l) / (x - l), 0, 1) ** 2,
            1 - (1 - fraction) * np.clip((r - u) / (r - x), 0, 1) ** 2,
        )
        h = barrier * (15 if reverse else 36)
        for edge in (l, r):
            d.wire((edge, 73), (edge, 193), c=s.RULE, w=0.55)
        d.wire(*zip(u, 88 + h * step), c=B, w=1.6)
        d.wire(*zip(u, 190 - h * step), c=O, w=1.6)
        d.label(x - 80, 109, "Potential\n" + r"$\phi(x)$", B, 8.5)
        d.label(x - 80, 165, "Energy\n" + r"$U_e(x)$", O, 8.5)
        d.label(
            x + 78,
            138,
            [r"$q(V_{\rm bi}+V_R)$", r"$qV_{\rm bi}$", r"$q(V_{\rm bi}-V_{BE})$"][
                0 if reverse else j + 1
            ],
            O,
            8.2,
        )
        d.arrow((x - 104, 201), (x + 104, 201), c=I)
        d.label(x, 214, "Position through junction", z=8.5)
    d.finish("depletion" if reverse else "barrier")


def transistor():
    junction(False)
    d = Drawing(307)
    badge(d, 11, 12, "A")
    d.label(129, 12, "Electron path through silicon", B, 10)
    for x, w, t, col in [
        (51, 92, "Emitter (E)\n$n^+$  electrons", s.CRYSTAL),
        (130, 66, "Base (B)\n$p$  holes", s.TARGET),
        (210, 94, "Collector (C)\n$n$  electrons", s.CRYSTAL),
    ]:
        d.box(x, 69, w, 61, t, col, 8.5)
        d.wire((x, 38), (x, 27))
    for x, w in [(97, 6), (163, 13)]:
        d.box(x, 69, w, 61, "", s.TRACKER)
    d.arrow((26, 90), (239, 90))
    d.label(130, 113, "Violet bands mark depleted junctions", P, 8)
    badge(d, 281, 12, "B")
    d.label(375, 12, "Conventional current", B, 10)
    d.npn(376, 75)
    d.arrow((292, 75), (358, 75))
    d.arrow((376, 29), (376, 55))
    d.arrow((376, 95), (376, 121))
    for x, y, t in [
        (314, 63, r"Base  $I_B$"),
        (420, 40, r"Collector  $I_C$"),
        (419, 109, r"Emitter  $I_E$"),
    ]:
        d.label(x, y, t)
    d.label(311, 109, r"$I_E=I_C+I_B$")
    badge(d, 11, 145, "C")
    d.label(122, 145, "Electron path under bias", B, 9.5)
    a = plot_area(d, 39, 173, 166, 92)
    x = np.linspace(0, 1, 401)
    energy = 0.42 * (1 + np.tanh(32 * (x - 0.36))) - 0.76 * (
        1 + np.tanh(20 * (x - 0.61))
    )
    a.plot(x, energy, c=O)
    a.set(
        xlim=(0, 1),
        ylim=(-0.87, 1.16),
        yticks=[],
        xticks=[0.15, 0.48, 0.84],
        xticklabels=["Emitter", "Base", "Collector"],
    )
    a.set_xlabel("Position in silicon", labelpad=3)
    a.set_ylabel("Electron energy", labelpad=2)
    a.annotate(
        "Collection",
        (0.69, -0.63),
        (0.69, 0.13),
        fontsize=8,
        arrowprops={"arrowstyle": "->", "color": I},
    )
    badge(d, 240, 145, "D")
    d.label(354, 145, "Current at fixed collector voltage", B, 9.5)
    a = plot_area(d, 282, 173, 162, 92)
    u = np.linspace(-1, 1, 201)
    a.plot(u, np.exp(-u), c=B)
    a.plot(u, np.exp(u), c=O)
    a.set(
        xlim=(-1, 1),
        ylim=(0, 3.6),
        xticks=[-1, 0, 1],
        xticklabels=[r"$-V_T$", 0, r"$+V_T$"],
    )
    a.set_ylabel("Relative current", labelpad=2)
    a.set_xlabel("Voltage shift", labelpad=3)
    a.text(-0.85, 2.95, "Vary emitter\nbase fixed", color=B, ha="left", fontsize=8)
    a.text(0.85, 2.95, "Vary base\nemitter fixed", color=O, ha="right", fontsize=8)
    a.scatter([0], [1], s=12, color=I, zorder=5)
    d.finish("injection")


def circuit(d, x, y, mode="full"):
    def p(a, b):
        return x + a, y + b

    def branch(a, b, e, f, k, t, u, v, c=I):
        d.part(*p(a, b), *p(e, f), k, c)
        d.label(*p(u, v), t, c)

    dc = mode == "dc"
    simple = mode == "simple"
    d.ground(*p(105, 166))
    if simple:
        d.arrow(p(-65, 8), p(9, 8), c=B)
        d.label(*p(-28, -3), r"DC input  $V_{CC}$", B, 10)
        d.wire(p(9, 8), p(105, 8))
        d.wire(p(105, 166), p(187, 166))
        branch(51, 8, 51, 84, "R", r"$R_B$", 36, 46)
        d.dot(*p(51, 8))
    else:
        d.wire(p(10, 8), p(145, 8))
        d.wire(p(10, 166), p(187, 166))
        branch(10, 8, 10, 166, "V", "$V_{CC}$", 19, 65)
        branch(51, 8, 51, 84, "R", r"$R_1$", 63, 46)
        branch(51, 84, 51, 166, "R", r"$R_2$", 39, 125)
    d.wire(p(51, 84), p(87, 84))
    d.npn(*p(105, 84))
    d.wire(p(105, 48), p(105, 64))
    d.wire(p(105, 104), p(105, 119))
    if not simple:
        d.dot(*p(51, 84))
    if mode == "full":
        branch(76, 84, 76, 166, "C", r"$C_B$", 87, 138)
        d.dot(*p(76, 84))
        branch(31, 8, 31, 166, "C", r"$C_D$", 21, 105)
        branch(187, 48, 220, 48, "C", r"$C_o$", 205, 35)
        d.label(*p(212, 61), "out", z=8)
    if not simple:
        d.label(*p(71, 74), "B", P)
        d.label(*p(69, 17), "Supply", z=8)
    if dc:
        d.wire(p(105, 8), p(105, 48))
        d.label(*p(143, 32), r"$\bar V_C=V_{CC}$")
        d.label(*p(71, 100), r"$\bar V_B$")
        d.label(*p(132, 113), r"$\bar V_E$")
        d.label(*p(141, 143), r"$\bar I_E$")
        d.arrow(p(55, 84), p(82, 84), c=P)
        d.label(*p(64, 67), r"$\bar I_B$", P)
        d.arrow(p(95, 16), p(95, 46))
        d.arrow(p(118, 126), p(118, 157))
        d.arrow(p(43, 32), p(43, 59))
        d.arrow(p(43, 97), p(43, 113))
    else:
        branch(105, 8, 105, 48, "L", "L", 93, 27)
        if simple:
            d.arrow(p(187, 48), p(239, 48), c=O)
            d.label(*p(213, 37), r"$V_{\rm out}$", O, 10)
        else:
            branch(145, 8, 145, 48, "R", "R", 160, 28)
            d.dot(*p(145, 48))
        d.wire(p(105, 48), p(187, 48))
        branch(187, 48, 187, 119, "C", "$C_1$", 172, 83, B)
        branch(187, 119, 187, 166, "C", "$C_2$", 172, 144, B)
        d.wire(p(105, 119), p(187, 119), c=B, w=1.6)
        for u, v in [(105, 8), (105, 48), (187, 48), (187, 119), (105, 119)]:
            d.dot(*p(u, v))
        d.label(*p(147, 107), "Feedback" if simple else "tap", B, 8)
    branch(105, 119, 105, 166, "R", "$R_E$", 91, 151)
    if not simple:
        d.label(*p(95, 55), "C", O)
        d.label(*p(95, 113), "E", B)


def simple_colpitts():
    d = Drawing(202)
    circuit(d, 80, 21, "simple")
    # Show the collector voltage before any output coupling capacitor.
    d.label(391, 18, r"Output at $f_0$", O, 10)
    d.ax.plot([339, 445], [69, 69], color=s.EDGE, lw=0.7, ls="--")
    phase = np.linspace(0, 5 * pi, 240)
    d.wire(*zip(np.linspace(339, 445, len(phase)), 69 - 23 * np.sin(phase)), c=O, w=1.4)
    d.arrow((339, 108), (448, 108), c=I)
    d.label(393, 120, "Time")
    d.finish("simple_colpitts")


def colpitts():
    d = Drawing(205)
    for x, t in [
        (2, "1    Set the base voltage"),
        (213, "2    Set the emitter current"),
    ]:
        d.label(x + 109, 11, t, B, 10)
    d.part(20, 36, 20, 180, "V")
    d.label(42, 97, "$V_{CC}$")
    d.wire((20, 36), (104, 36))
    d.wire((20, 180), (104, 180))
    d.part(104, 36, 104, 108, "R")
    d.part(104, 108, 104, 180, "R")
    d.ground(104, 180)
    d.label(75, 72, "$R_1$")
    d.label(75, 144, "$R_2$")
    d.wire((104, 108), (130, 108))
    d.dot(104, 108)
    d.label(161, 108, r"$V_{\rm open}$", P)
    d.arrow((118, 52), (118, 91))
    d.arrow((118, 126), (118, 165))
    d.label(153, 70, "Same")
    d.label(153, 82, "current")
    circuit(d, 231, 21, "dc")
    d.finish("bias")

    d = Drawing(180)
    for j, t in enumerate(["3    Split the capacitor", "4    Connect the emitter"]):
        x = 10 + j * 223
        d.label(x + 101, 10, t, B, 10)
        d.wire((x + 15, 49), (x + 126, 49))
        d.label(x + 72, 35, "Collector swing  $v_C$", O)
        for dx, k in [(15, "L"), (63, "R")]:
            d.part(x + dx, 49, x + dx, 153, k)
            d.ground(x + dx, 153)
            d.label(x + dx + 14, 100, k)
        for a, b, k in [(49, 102, "$C_1$"), (102, 153, "$C_2$")]:
            d.part(x + 126, a, x + 126, b, "C", B)
            d.label(x + 108, (a + b) / 2, k, B)
        d.ground(x + 126, 153)
        d.dot(x + 126, 102)
        d.wire((x + 126, 102), (x + 180, 102), c=B, w=1.6)
        if j:
            d.part(x + 180, 49, x + 180, 102, "A", O)
            d.wire((x + 126, 49), (x + 180, 49))
            d.label(x + 196, 75, "$i_C$", O)
            d.part(x + 180, 102, x + 180, 153, "R")
            d.ground(x + 180, 153)
            d.label(x + 198, 128, "$R_E$")
            d.label(x + 154, 91, "$v_E$", B)
        else:
            d.label(x + 167, 90, "Open tap", B)
            d.ax.add_patch(Circle((x + 180, 102), 2.5, ec=B, fc="white", zorder=3))
    d.label(
        230,
        173,
        "Small changes about the bias point     •     Supply and base held at AC ground",
        z=8.5,
    )
    d.finish("tap")

    d = Drawing(208)
    d.label(
        230,
        10,
        "5    Hold the base steady and couple the output to the next stage",
        B,
        10,
    )
    circuit(d, 1, 22)
    for y, title, label in [
        (42, "$C_D$    Supply bypass", "Supplies rapid changes in current"),
        (88, "$C_B$    Base bypass", "Keeps the base at its bias voltage"),
        (134, "$C_o$    Output coupling", "Blocks the collector bias"),
    ]:
        d.label(340, y, title, B, 10)
        d.label(340, y + 17, label)
    d.box(339, 185, 211, 28, "Output   •   AC collector voltage", s.CRYSTAL)
    d.finish("complete")


def model(theta):
    # SI units. Peak phasors, finite emitter resistor and infinite current gain.
    jw = 2j * pi * 1e8
    c1, c2 = 50e-12, 450e-12
    gm = 0.0018 / 0.026
    h = jw * c1 / (0.001 + gm + jw * (c1 + c2))
    Y = (0.001 + jw * c2) * h
    L = 1 / (jw.imag * Y.imag)
    resistance = -1 / Y.real
    vc = 0.01 * np.exp(1j * theta)
    ve = h * vc
    ic = -gm * ve
    il = -vc / (jw * L)
    i1 = jw * c1 * (vc - ve)
    i2 = jw * c2 * ve
    np.testing.assert_allclose(il - vc / resistance, ic + i1, atol=1e-15)
    np.testing.assert_allclose(ic + i1, i2 + 0.001 * ve, atol=1e-15)
    return np.real([vc, ve, ic, il, i1, i2, vc / resistance])


def response_plots():
    # Resistive source feeding a sinusoidal load, normalized by R times peak current.
    t = np.linspace(0, 3, 601)
    phase = np.exp(2j * pi * t)
    d = Drawing(180)
    for j, title in enumerate(
        [r"Supply or base  •  bypass to ground", r"Output  •  series coupling"]
    ):
        ax = plot_area(d, 43 + 230 * j, 32, 174, 90)
        ax.set_title(title, fontsize=9)
        ax.set(xlim=(0, 3), xticks=range(4), xlabel="Time (periods)")
        if j == 0:
            before = -phase.real
            after = -(phase / (1 + 6j)).real
            ax.set(ylabel="Relative ripple", ylim=(-1.2, 1.2), yticks=[-1, 0, 1])
        else:
            before = 1.5 + phase.real
            after = (phase * 20j / (1 + 20j)).real
            ax.set(ylabel="Relative voltage", ylim=(-1.2, 2.7), yticks=[-1, 0, 1, 2])
        ax.plot(t, before, color=O, label="Without capacitor")
        ax.plot(t, after, color=B, label="With capacitor")
    d.fig.legend(
        *ax.get_legend_handles_labels(),
        loc="lower center",
        ncol=2,
        frameon=False,
        fontsize=9,
    )
    d.finish("bypass")

    # Illustrative cycle-averaged energy balance. Time in initial energy growth times.
    t = np.linspace(0, 16, 3201)
    energy = 1 / (1 + np.exp(8 - t))
    supplied = energy * (2 - energy)
    loss = energy
    np.testing.assert_allclose(supplied - loss, energy * (1 - energy), atol=1e-14)
    d = Drawing(224)
    for j, title in enumerate(["A small disturbance grows", "The amplitude settles"]):
        d.label(143 + j * 197, 10, title, B, 10)
    top = plot_area(d, 53, 25, 392, 67)
    bottom = plot_area(d, 53, 127, 392, 65)
    top.plot(t, np.sqrt(energy) * np.cos(2 * pi * 3 * t), color=B, lw=1)
    top.set(ylabel="Output / final peak", ylim=(-1.1, 1.1), yticks=[-1, 0, 1])
    bottom.plot(t, supplied, color=B, label="Power from feedback")
    bottom.plot(t, loss, color=O, ls="--", label="Resistive loss")
    bottom.fill_between(t, loss, supplied, color=s.CRYSTAL, zorder=0)
    bottom.set(
        ylabel="Relative power",
        ylim=(0, 1.12),
        yticks=[0, 0.5, 1],
        xlabel="Elapsed time (oscillation periods)",
    )
    bottom.legend(
        loc="lower left", bbox_to_anchor=(0, 1), ncol=2, frameon=False, fontsize=9
    )
    for ax in (top, bottom):
        ax.set(
            xlim=(0, 16), xticks=np.arange(0, 17, 2), xticklabels=np.arange(0, 49, 6)
        )
    top.tick_params(labelbottom=False)
    bottom.annotate(
        "Net gain",
        (8, 0.62),
        (4, 0.74),
        fontsize=9,
        color=I,
        arrowprops={"arrowstyle": "->", "color": I},
    )
    bottom.text(13, 0.52, "Equal powers", ha="center", color=I, fontsize=9)
    d.finish("startup")


def phases():
    # SI component choices in model() set the shape, not an operating target.
    x = np.linspace(0, 360, 721)
    v, e, c, l, a, b, r = model(np.deg2rad(x))
    d = Drawing(485)
    circuit(d, 103, 2)
    for u, top, bot, t, col in [
        (220, 17, 43, "$i_L$", I),
        (242, 66, 99, "$i_C$", O),
        (322, 71, 102, "$i_1$", B),
        (322, 128, 159, "$i_2$", B),
    ]:
        d.arrow((u, top), (u, bot), c=col)
        d.label(u + 10, (top + bot) / 2, t, col)
    d.arrow((323, 50), (355, 50))
    d.label(361, 50, r"$v_{\rm out}$", B, 10, "left")
    d.label(248, 132, r"$v_E$", B, 10)
    d.label(269, 39, r"$v_C$", B, 10)
    d.label(185, 99, "+", P, 10)
    d.label(199, 106, "−", P, 10)
    d.label(221, 93, r"$v_{BE}$", P, 10)
    d.label(
        230,
        193,
        "AC components relative to each signal’s peak    •    positive currents follow the arrows",
        z=8.5,
    )
    for j, (t, y, col) in enumerate(
        [
            (r"Output   $v_{\rm out}$", v, B),
            ("Emitter   $v_E$", e, B),
            ("Junction   $v_{BE}$", -e, P),
            ("Transistor   $i_C$", c, O),
            ("Inductor   $i_L$", l, I),
            ("Upper   $i_1$", a, B),
            ("Lower   $i_2$", b, B),
        ]
    ):
        ax = plot_area(d, 117, 205 + j * 36, 332, 26)
        ax.set(
            xlim=(0, 360), xticks=range(0, 361, 90), yticks=[-1, 0, 1], ylim=(-1.1, 1.1)
        )
        ax.grid(axis="x")
        ax.tick_params(labelbottom=j == 6)
        ax.plot(x, y / np.max(abs(y)), color=col, lw=2 if not j else 1.25)
        d.label(43, 218 + j * 36, t, col)
        if j == 6:
            ax.set_xlabel("Phase of the output (degrees)", labelpad=1)
    d.finish("phases")
    port = c + a
    np.testing.assert_allclose(np.mean((v * (r + port))[:-1]), 0, atol=1e-15)
    scale = np.mean((v * r)[:-1])
    d = Drawing(153)
    for j, (title, current, col) in enumerate(
        [("Resistor absorbs energy", r, O), ("Feedback supplies energy", port, B)]
    ):
        ax = plot_area(d, 55 + 222 * j, 29, 163, 82)
        ax.set(xlim=(0, 360), xticks=[0, 90, 180, 270, 360])
        ax.plot(x, v * current / scale, c=col)
        mean = np.mean((v * current)[:-1]) / scale
        ax.axhline(mean, c=I, lw=0.9)
        ax.set_title(title, color=col, fontsize=9)
        ax.set_xlabel("Phase (degrees)", labelpad=1)
        ax.set_ylabel("Relative power", labelpad=2)
        d.label(132 + j * 222, 147, f"Mean   {mean:+.0f}", col)
    d.finish("power")


def tuning():
    junction(True)
    d = Drawing(210)
    circuit(d, 0, 20)
    d.label(110, 9, "Tunable Colpitts oscillator", B, 10)
    d.wire((175, 68), (175, 41), (254, 41), c=P)
    d.dot(175, 68)
    d.part(254, 41, 254, 90, "C", P)
    d.label(272, 64, "$C_s$", P)
    d.part(254, 90, 254, 152, "D", P)
    d.label(272, 122, "$C_j$", P)
    d.ground(254, 152)
    d.part(254, 90, 312, 90, "R")
    d.dot(254, 90)
    d.label(283, 78, "$R_b$")
    d.part(312, 90, 312, 152, "C")
    d.ground(312, 152)
    d.label(300, 120, "$C_b$")
    d.wire((312, 90), (312, 61))
    d.label(312, 51, r"$V_{\rm ctrl}$", P)
    for j, t in enumerate(
        ["Block DC", "Isolate bias", "Vary capacitance", "Filter noise"]
    ):
        d.label(
            399, 39 + 29 * j, ["$C_s$", "$R_b$", "$C_j$", "$C_b$"][j] + "   " + t, z=8.5
        )
    d.box(340, 181, 55, 25, "VCO", s.CRYSTAL)
    d.arrow((233, 181), (312, 181), c=P)
    d.arrow((368, 181), (455, 181))
    d.label(271, 170, "Tuning (V)", P, 8)
    d.label(414, 170, "RF signal", B, 8)
    d.finish("varactor")

    # Normalize to the untuned frequency. The chosen capacitance ratios
    # illustrate one shape without prescribing physical component values.
    d = Drawing(154)
    u = np.linspace(0, 5, 501)
    cj = 1 / np.sqrt(1 + u)
    f = np.sqrt(1.5 / (1 + cj / (1 + cj)))
    for j, (v, title, col) in enumerate(
        [(cj, "Junction capacitance", P), (f, "Oscillation frequency", B)]
    ):
        a = plot_area(d, 48 + 228 * j, 30, 173, 86)
        a.plot(u, v, color=col)
        a.set_title(title, fontsize=9.5, color=col)
        a.set(xlim=(0, 5), xticks=[0, 5], xticklabels=["0", "High"], yticks=[1])
        a.set_ylabel([r"$C_j/C_j(0)$", r"$f/f(0)$"][j])
        a.set_xlabel("Reverse voltage", labelpad=1)
    d.finish("tuning")


def quartz():
    d = Drawing(172)
    for j, (title, dx) in enumerate(
        [("Apply a field", 12), ("Reverse the field", -12), ("Sense the motion", 12)]
    ):
        x = j * 152 + 75
        d.label(x, 12, title, B, 10)
        # Relative shear of opposite faces about the midplane.
        d.ax.add_patch(
            mpl.patches.Polygon(
                [
                    (x - 39 + dx, 53),
                    (x + 39 + dx, 53),
                    (x + 39 - dx, 102),
                    (x - 39 - dx, 102),
                ],
                fc=s.CRYSTAL,
                ec=B,
            )
        )
        for y, sign in [(53, 1), (102, -1)]:
            center = x + dx * sign
            d.wire((center - 39, y), (center + 39, y), c=I, w=2)
            for shift in [-24, 0, 24]:
                d.label(
                    center + shift,
                    y + 10 * sign,
                    "+" if sign * dx * (1 if j < 2 else -1) > 0 else "−",
                    O,
                    10,
                )
            yy = 36 if sign == 1 else 119
            d.arrow((x - sign * dx * 2, yy), (x + sign * dx * 2, yy), c=P)
        if j < 2:
            d.arrow((x, 78 - 12 * np.sign(dx)), (x, 78 + 12 * np.sign(dx)), c=O)
        else:
            d.wire((x + 39 + dx, 53), (x + 63, 53), (x + 63, 69))
            d.wire((x + 39 - dx, 102), (x + 63, 102), (x + 63, 87))
            d.ax.add_patch(Circle((x + 63, 78), 9, fc=s.PAPER, ec=I))
            d.label(x + 63, 78, "V")
        d.label(
            x,
            139,
            [
                "Upper face moves right",
                "Upper face moves left",
                "Moving faces induce voltage",
            ][j],
            z=8.4,
        )
    d.label(
        230,
        162,
        "Violet arrows show shear motion. Orange arrows show the applied electric field.",
        z=8.5,
    )
    d.finish("shear")

    d = Drawing(187)
    for j, span in enumerate([4e4, 50]):
        u = np.linspace(-1, 1, 8001) * span
        a = plot_area(d, 48 + j * 225, 43, 174, 103)
        for q, c, label in [
            (100, B, "LC   Q = 100"),
            (50000, O, "Quartz   Q = 50,000"),
        ]:
            a.plot(u, 1 / (1 + (2 * q * u * 1e-6) ** 2), c=c, label=label)
        if not j:
            a.set_yscale("log")
            a.set_ylim(1e-8, 2)
            a.set_xticks([-40000, 0, 40000])
            a.set_ylabel("Relative power", labelpad=1)
        else:
            a.set_ylim(0, 1.08)
            a.set_ylabel("Relative power", labelpad=1)
        a.set_xlim(-span, span)
        a.set_title(
            ["Wide view   •   log power", "Quartz peak   •   linear power"][j],
            fontsize=9,
        )
    d.fig.legend(
        *a.get_legend_handles_labels(), loc="upper center", ncol=2, borderaxespad=0
    )
    d.label(230, 177, "Frequency offset from each resonance (parts per million)")
    d.finish("quality")

    d = Drawing(191)
    d.label(106, 12, "Why a crystal has two resonances", B, 10)
    d.label(342, 12, "Adjusting the parallel resonance", P, 10)
    for x in (24, 190):
        d.wire((x, 49), (x, 155))
        d.dot(x, 101)
        d.dot(x, 155)
    for j, (k, t) in enumerate(
        [("R", "Friction"), ("L", "Inertia"), ("C", "Elasticity")]
    ):
        x = 24 + 55 * j
        d.part(x, 49, x + 55 + (j == 2), 49, k)
        d.label(x + 27, 33, t, z=8.5)
        d.label(x + 27, 65, "$" + k + "_m$")
    d.part(24, 101, 190, 101, "C")
    d.label(107, 86, "$C_0$   fixed electrodes")
    d.part(24, 155, 190, 155, "C", P)
    d.label(107, 139, r"$C_\ell$   adjustable load", P)
    d.wire((4, 101), (24, 101))
    d.wire((190, 101), (210, 101))
    d.label(107, 178, "Crystal and external load")
    a = plot_area(d, 268, 39, 176, 104)
    # Lossless two-terminal model with small motional loss for finite peaks.
    f = np.linspace(0.94, 1.22, 3001)
    for c, k, t in [(P, 3, "Smaller load"), (B, 7, "Larger load")]:
        z = 1 / (1 / (0.004 + 1j * (f - 1 / f)) + 1j * f * k)
        a.plot(f, abs(z), c=c, label=t)
    a.set(
        xlim=(0.94, 1.22), yscale="log", yticks=[], xticks=[1], xticklabels=[r"$f_s$"]
    )
    a.minorticks_off()
    a.set_ylabel("Impedance magnitude")
    a.set_xlabel("Drive frequency", labelpad=1)
    a.annotate(
        "Series dip",
        (1, 0.005),
        (0.942, 0.09),
        fontsize=8,
        arrowprops={"arrowstyle": "->", "color": I},
    )
    a.legend(loc="lower right", fontsize=7.5)
    d.finish("quartz")


def comparison_circuit(d, late):
    """Draw the switch state between rising edges and nearby signal histories."""
    sign = 1 if late else -1
    title = ("Late return   •   Charge the filter" if late
             else "Early return   •   Discharge the filter")
    d.label(5, 9, title, B, 11, "left")
    d.label(455, 9, "Higher bias, faster VCO" if late else "Lower bias, slower VCO",
            O, 10, "right")

    def signal(x, y, points, color):
        # All traces use the same time scale. The two edges occur at 12 and 36.
        d.ax.add_patch(Rectangle((x + 12, y - 9), 24, 18, fc=s.GRID, ec="none"))
        d.wire(*[(x + t, y - 5 * v) for t, v in points], c=color, w=1.3)

    # Positive-edge D flip-flops, active-high asynchronous clear.
    for j, (name, y, col) in enumerate([("Reference", 57, B), ("Return", 165, I)]):
        d.box(101, y, 52, 52, "", s.PAPER)
        d.label(84, y - 11, "D")
        d.label(117, y - 11, "Q")
        d.label(101, y + (18 if not j else -18), "CLR", z=7)
        d.wire((75, y + 7), (81, y + 12), (75, y + 17))
        d.wire((67, y - 11), (75, y - 11))
        d.label(61, y - 11, "1")
        active = late if j == 0 else not late
        edge = 12 if active else 36
        signal(3, y - 4, [(0, -1), (edge, -1), (edge, 1), (48, 1)], col)
        d.label(31, y + 23, name, col, z=8.5)
        d.arrow((6, y + 12), (74, y + 12), c=col)
        d.wire((127, y - 11), (190, y - 11))
        d.dot(190, y - 11)
        d.wire((190, y - 11), (190, 103 + j * 16), (169, 103 + j * 16))
        level = 1 if active else -1
        signal(196, y - 26, [(0, -1), (12, -1), (12, level),
                             (36, level), (36, -1), (48, -1)], P)
        d.label(222, y, ["Charge", "Discharge"][j], P, 8.5)
        d.arrow((190, y - 11), (251, y - 11), (271, 71 + j * 80), c=P)
    # Left-facing AND.
    angle = np.linspace(-pi / 2, pi / 2, 81)
    d.wire((169, 96), (169, 126), (154, 126))
    d.wire((169, 96), *zip(154 - 15 * np.cos(angle), 111 + 15 * np.sin(angle)))
    d.wire((139, 111), (101, 111))
    d.wire((101, 83), (101, 139))
    d.dot(101, 111)
    d.label(77, 111, "Reset", z=8)
    d.label(153, 111, "AND", z=7)
    # Ideal switched current sources with the same downward current direction.
    x = 287
    d.label(x, 26, r"$V_{CC}$")
    for y in (47, 178):
        d.ax.add_patch(Circle((x, y), 10, fill=False, ec=I))
        d.arrow((x, y - 6), (x, y + 6), c=I)
        d.label(x + 22, y, "$I_p$")
    d.wire((x, 32), (x, 37))
    for y, closed in [(65, late), (143, not late)]:
        for pos in (y, y + 15):
            d.ax.add_patch(Circle((x, pos), 1.7, fill=False, ec=I))
        if closed:
            d.wire((x, y + 13), (x, y + 2), c=P, w=2)
        else:
            d.wire((x, y + 13), (x - 10, y + 1))
    d.wire((x, 57), (x, 63))
    d.wire((x, 82), (x, 141))
    d.wire((x, 160), (x, 168))
    d.wire((x, 188), (x, 199))
    d.ground(x, 199)
    d.dot(x, 111)
    d.arrow((x, 111), (453, 111), c=O)
    signal(297, 94, [(0, 0), (12, 0), (12, sign), (36, sign), (36, 0), (48, 0)], I)
    d.label(321, 77, "$+I_p$" if late else "$-I_p$", z=9)
    d.label(404, 47, r"$V_{\rm tune}$", O, 10)
    d.label(404, 98, "To varactor", O)
    signal(380, 73, [(0, -sign), (12, -sign), (36, sign), (48, sign)], O)
    d.part(351, 111, 351, 199, "C")
    d.label(367, 155, "$C_f$")
    d.part(413, 111, 413, 155, "R")
    d.part(413, 155, 413, 199, "C")
    for u in (351, 413):
        d.dot(u, 111)
        d.ground(u, 199)
    d.label(433, 133, "$R_d$")
    d.label(433, 177, "$C_d$")


def electronics():
    d = Drawing(560)
    for x, label in [(119, "Phase and frequency detector"), (287, "Charge pump"),
                     (400, "Loop filter")]:
        d.label(x, 10, label, z=10)
    for top, late in [(24, True), (248, False)]:
        d.wire((5, top - 4), (455, top - 4), c=s.RULE, w=0.65)
        panel = Drawing(212, parent=d, top=top)
        comparison_circuit(panel, late)
    d.wire((5, 468), (455, 468), c=s.RULE, w=0.65)
    d.label(230, 481, "Feedback divider   •   Two VCO cycles per return cycle", B, 10)
    d.box(230, 525, 54, 46, "", s.PAPER)
    d.label(213, 515, "D")
    d.label(247, 515, r"$\overline{Q}$")
    d.label(247, 536, "Q")
    d.wire((203, 531), (209, 536), (203, 541))
    d.wire((257, 515), (276, 515), (276, 493), (185, 493), (185, 515), (203, 515))
    d.arrow((152, 536), (203, 536), c=O)
    d.arrow((257, 536), (308, 536), c=I)
    for x, period, label, c in [(13, 32, "VCO", O), (319, 64, "Return", I)]:
        d.label(x + 64, 509, label, c)
        t = np.arange(129)
        v = (t - 8) % period < period / 2
        d.ax.step(x + t, 542 - 15 * v, where="post", color=c, lw=1.3)
    d.finish("logic")


def synthesis():
    electronics()
    d = Drawing(167)
    for x, w, t, col in [
        (44, 80, "Quartz\n10 MHz", s.CRYSTAL),
        (151, 84, "Phase / freq.\ndetector", s.PANEL),
        (256, 79, "Pump and\nfilter", s.TRACKER),
        (388, 87, "Varactor\nVCO", s.TARGET),
    ]:
        d.box(x, 46, w, 33, t, col)
    for x, X, t, c in [
        (84, 109, "reference", B),
        (193, 216, "charge / drain", P),
        (296, 344, "control (V)", P),
        (432, 457, "RF", O),
    ]:
        d.arrow((x, 46), (X, 46), c=c)
        d.label((x + X) / 2, 16, t, c, 8)
    d.box(272, 95, 117, 29, "Count N cycles")
    d.arrow((442, 46), (442, 95), (331, 95), c=O)
    d.arrow((213, 95), (151, 95), (151, 63))
    d.label(82, 95, "feedback edges", B)
    d.box(272, 142, 183, 27, "Fractional accumulator", s.TRACKER)
    d.arrow((272, 128), (272, 110), c=P)
    d.label(346, 119, "cycle count", P, 8)
    d.finish("pll")

    d = Drawing(173)
    for j, (title, f) in enumerate(
        [
            ("Equal frequency    •    fixed offset", 1),
            ("Slower return    •    growing lag", 0.92),
        ]
    ):
        a = plot_area(d, 44, 23 + j * 76, 402, 43)
        x = np.linspace(0, 4, 1001)
        a.plot(x, np.sin(2 * pi * x), c=B, label="Reference")
        a.plot(x, np.sin(2 * pi * f * x - 0.65), c=O, label="Return")
        a.set(xlim=(0, 4), yticks=[-1, 0, 1], xticks=range(5))
        a.set_title(title, loc="left", fontsize=9)
        if not j:
            a.legend(
                ncol=2, loc="lower right", bbox_to_anchor=(1, 0.95), borderaxespad=0
            )
        a.set_ylabel("Signal", labelpad=2)
        a.tick_params(labelbottom=bool(j))
        if j:
            a.set_xlabel("Time in reference periods", labelpad=1)
    d.finish("slip")

    d = Drawing(255)
    for j, (title, delta, action) in enumerate(
        [
            ("Return is late", 0.12, "Speed up"),
            ("Return is early", -0.12, "Slow down"),
            ("Edges coincide", 0, "Hold speed"),
        ]
    ):
        x = 109 + 118 * j
        d.label(x + 54, 10, title, B, 9)
        t = np.linspace(0, 3.7, 2001)
        ref = np.arange(1, 4)
        fb = ref * (1 + delta)

        def pulses(start, end, t=t):
            return ((t[:, None] >= start) & (t[:, None] < end)).any(axis=1) * 1.0

        up = pulses(ref, fb)
        down = pulses(fb, ref)
        for v in ref:
            d.wire((x + 28 * v, 23), (x + 28 * v, 172), c=s.RULE, w=0.55)
        for k, (label, v, c) in enumerate(
            [
                ("Reference clock", pulses(ref, ref + 0.27), B),
                ("Divided return", pulses(fb, fb + 0.27), I),
                ("Charge filter", up, P),
                ("Discharge filter", down, P),
                ("Tuning voltage", np.cumsum(up - down) * t[1] + 1, O),
            ]
        ):
            y = 46 + k * 41
            if not j:
                d.label(51, y - 10, label, c, 8.7)
            d.wire((x, y), (x + 104, y), c=s.GRID)
            d.wire(*zip(x + 28 * t, y - 17 * v), c=c, w=1.3)
        d.arrow((x, 219), (x + 104, 219), c=I)
        d.label(x + 52, 231, action, O)
    d.label(
        230,
        248,
        "Time increases to the right. Each grey line marks a reference rising edge.",
        z=8.5,
    )
    d.finish("pfd")

    d = Drawing(163)
    for k, (label, edges) in enumerate(
        [("VCO", range(15)), ("÷  3", [0, 3, 6, 9, 12]), ("÷  3, 4", [0, 3, 7, 10, 14])]
    ):
        y = 34 + 43 * k
        d.label(33, y - 8, label)
        last = 70
        for i in edges:
            x = 70 + i * 26
            d.wire(
                (last, y),
                (x, y),
                (x, y - 16),
                (x + 10, y - 16),
                (x + 10, y),
                c=[I, B, O][k],
            )
            last = x + 10
        d.wire((last, y), (455, y), c=[I, B, O][k])
    for i in [0, 3, 7, 10, 14]:
        d.label(70 + i * 26, 134, str(i))
    d.label(230, 154, "Input cycle number")
    d.finish("divider")

    # Return intervals 3, 4, 3 periods. Choose equal early and late offsets.
    d = Drawing(230)
    ref = np.arange(4) * 3.5 + 1.75
    ret = np.array([2, 5, 9, 12])
    t = np.linspace(0, 14, 2801)
    charge = np.zeros_like(t)
    pump = np.zeros_like(t)
    for a, b in zip(ref, ret):
        start, stop = sorted((a, b))
        pump += np.sign(b - a) * ((t >= start) & (t < stop))
        charge += np.sign(b - a) * np.clip(t - start, 0, stop - start)
    np.testing.assert_allclose(charge[-1], 0)
    for j, (label, edges, col) in enumerate(
        [("Reference", ref, B), ("Return", ret, I)]
    ):
        y = 30 + j * 25
        d.label(42, y, label, col)
        for edge in edges:
            x = 105 + 24 * edge
            d.arrow((x, y + 8), (x, y - 8), c=col)
            if j:
                d.label(x + 7, y, "Late" if edge in (2, 9) else "Early", z=8, a="left")
            else:
                d.wire((x, y + 9), (x, 195), c=s.RULE, w=0.55)
    for j in range(2):
        ax = plot_area(d, 105, 77 + 76 * j, 336, 43)
        ax.set(xlim=(0, 14), xticks=range(0, 15, 2))
        if not j:
            ax.step(t, pump, where="post", color=P)
            ax.set(ylim=(-1.15, 1.15), yticks=[-1, 0, 1], yticklabels=["−1", "0", "+1"])
            ax.tick_params(labelbottom=False)
            d.label(40, 99, "Pump current\n" + r"$I/I_p$", P)
        else:
            for factor, col, label in [(1, B, "$C_f$"), (2, O, "$2C_f$")]:
                ax.plot(t, 4 * charge / factor, c=col, label=label)
            ax.set(ylim=(-0.1, 1.1), yticks=[0, 0.5, 1], xlabel="Time (VCO periods)")
            ax.legend(
                loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2, frameon=False
            )
            d.label(40, 174, "Voltage rise\n(relative)")
    d.finish("ripple")


def microwave_exchange():
    d = Drawing(174)
    for x, title, start, end, factor, sign in [
        (111, "Absorption", r"\psi_0,n", r"\psi_1,n-1", r"\sqrt{n}", 1),
        (349, "Emission", r"\psi_1,n", r"\psi_0,n+1", r"\sqrt{n+1}", -1),
    ]:
        d.label(x, 10, title, B, 11)
        d.label(x, 29, rf"$|{start}\rangle\ \longrightarrow\ |{end}\rangle$", z=11)
        for y, state, polarity in [(52, 1, "+"), (121, 0, "-")]:
            d.wire((x - 70, y), (x + 60, y))
            d.label(x - 88, y, rf"$|\psi_{state}\rangle$", z=11)
            d.label(x + 83, y, "$" + polarity + r"\hbar\omega_0/2$", z=10)
        d.ax.plot([x - 70, x + 60], [86.5, 86.5], ls="--", lw=0.8, color=s.EDGE)
        d.label(x + 83, 86.5, "0", z=10)
        d.arrow((x - 21, 86.5 + 33 * sign), (x - 21, 86.5 - 33 * sign), c=O)
        d.label(x + 4, 72, r"$\hbar\omega_0$", O, 11)
        d.label(x, 139, "Mode loses one photon" if sign > 0 else "Mode gains one photon")
        d.label(x, 159, "Amplitude factor   $" + factor + "$", B, 10)
    d.wire((230, 4), (230, 170), c=s.RULE, w=0.6)
    d.finish("exchange_photon")


def rubidium_atom(d, x, y):
    d.ax.add_patch(Circle((x, y), 7, fc=s.CRYSTAL, ec=B, lw=0.7, zorder=2.5))
    d.label(x, y, "Rb", B, 7.5)


def clock_cell():
    """Laser passes through the cavity apertures and the sealed vapor cell."""
    d = Drawing(169)
    d.label(230, 10, "Microwave cavity", I, 10)
    for y, edge in [(23, 60), (125, 89)]:
        d.wire((119, edge), (119, y), (341, y), (341, edge), c=s.EDGE, w=3)
    d.ax.add_patch(mpl.patches.FancyBboxPatch(
        (142, 37), 176, 74, boxstyle="round,pad=0,rounding_size=12",
        fc=s.PANEL, ec=B, lw=0.8))
    d.label(230, 48, r"Glass cell with $^{87}$Rb vapor", B)
    d.box(41, 74, 78, 37, "Pump laser\n795 nm", s.CRYSTAL)
    d.box(418, 74, 80, 37, "Photodiode", s.CRYSTAL)
    d.label(418, 43, "Transmitted light", B, 8.5)
    for y, end in [(66, 200), (74, 378), (82, 266)]:
        d.arrow((80, y), (end, y))
    for x, y in [(168, 91), (207, 66), (230, 98), (273, 82), (291, 60), (193, 97)]:
        rubidium_atom(d, x, y)
    d.label(68, 147, "Microwave source\nVariable frequency", O, 9)
    d.wire((117, 147), (215, 147), (215, 118), c=O, w=1.2)
    # Coupling loop connects the microwave feed to the cavity wall.
    d.wire((215, 118), (234, 118), (234, 125), c=O, w=1.2)
    t = np.linspace(0, 1, 160)
    d.wire(*zip(136 + 60*t, 137 + 4*np.sin(8*pi*t)), c=O)
    d.label(291, 144, "Coupling loop", O)
    d.wire((256, 139), (242, 132), (228, 118), c=O, w=0.6)
    d.finish("vapor_cell")


def atoms():
    clock_cell()
    microwave_exchange()
    d = Drawing(238)
    for j, title in enumerate(["Microwaves off resonance", "Microwaves on resonance"]):
        x = 5 + j * 235
        d.label(x + 108, 10, title, B, 10)
        for y, state in [(43, r"$5P_{1/2},\ F'=2$"), (119, r"$5S_{1/2},\ F=2$"),
                         (184, r"$5S_{1/2},\ F=1$")]:
            d.wire((x + (16 if y == 119 else 4), y), (x + 211, y))
            d.label(x + (71 if y == 184 else 43), y - 10, state, z=9)
        d.arrow((x + 9, 183), (x + 9, 44), c=B)
        d.label(x + 42, 72, "Pump laser\n795 nm", B)
        for start, end, y in [(85, 82, 119), (113, 119, 184)]:
            t = np.linspace(0, 1, 240)
            d.arrow(*zip(x + start + t * (end - start) + 3 * np.sin(14*pi*t),
                         44 + (y - 53) * t), (x + end, y - 1), c=G)
        d.label(x + 165, 66, "Spontaneous\ndecay", G, 8.5)
        if j:
            d.arrow((x + 22, 183), (x + 22, 120), c=O)
            d.arrow((x + 31, 120), (x + 31, 183), c=O)
            d.label(x + 74, 145, "6.835 GHz\n"+r"$m_F=0$ states", O, 8.5)
        # Keep six atoms in both snapshots. The counts are illustrative.
        for y, count in [(119, 4 if j else 5), (184, 2 if j else 1)]:
            for i in range(count):
                rubidium_atom(d, x + 135 + 17*i, y - 8)
        d.label(x + 108, 203, ("Less" if j else "More") + " light at the photodiode", B, 9)
    d.wire((230, 0), (230, 212), c=s.RULE, w=0.65)
    d.label(230, 226, "Six illustrative atoms per panel. Energy gaps are schematic.", z=8.5)
    d.finish("pumping")

    d = Drawing(357)

    def atom(x, y, absorbs):
        color = O if absorbs else P
        d.ax.add_patch(Circle((x, y), 5.1, ec=color, lw=1.1,
                              fc=color if absorbs else "none", zorder=4))

    # Accumulated scattering events, not a snapshot of level populations.
    fluorescence = {0: (-12, -18), 1: (17, -35), 2: (-13, -52),
                    3: (17, 45), 5: (-22, 21)}
    for j, name in enumerate(["Below resonance", "On resonance", "Above resonance"]):
        x = 153 * j
        d.label(x + 76, 12, name, B, 9.4)
        d.label(x + 77, 28, "Rb vapor", P, 8.5)
        d.box(x + 76, 90, 83, 101, "", s.PANEL)
        d.box(x + 14, 90, 15, 86, "", s.CRYSTAL)
        d.box(x + 139, 90, 15, 86, "", s.TARGET)
        for n, offset in enumerate([75, 97, 56, 83, 63, 77]):
            y = 52.5 + n * 15
            xx = x + offset
            absorbs = n == 2 or (j == 1 and n in fluorescence)
            atom(xx, y, absorbs)
            d.arrow((x + 22, y), (xx - 5 if absorbs else x + 131, y), c=B)
            if absorbs:
                # Show fluorescence leaving the direct beam in either direction.
                dx, dy = fluorescence[n]
                t = np.linspace(0.09, 0.87, 120)
                pts = list(zip(xx + dx * t + 2.6 * np.sin(8 * pi * t), y + dy * t))
                d.arrow(*pts, (xx + dx, y + dy), c=O)
        d.label(x + 16, 149, "Laser", B, 8)
        d.label(x + 126, 149, "Photodiode", O, 8)
        d.label(x + 77, 165, "Less light" if j == 1 else "More light", B)
    atom(57, 188, True)
    d.label(69, 188, "Absorbed and re-emitted light", a="left")
    atom(245, 188, False)
    d.label(257, 188, "No absorption shown", a="left")
    a = plot_area(d, 76, 217, 306, 99)
    x = np.linspace(-2, 2, 501)
    a.plot(x, transmission(x), c=B)
    for u in [-1.5, 0, 1.5]:
        a.plot(u, transmission(u), "o", c=O, ms=5)
    a.set(
        xticks=[-1.5, 0, 1.5],
        xticklabels=["Below", r"$f_c$", "Above"],
        yticks=[],
        ylim=(0.89, 1.005),
        xlim=(-2, 2),
    )
    a.set_ylabel("Photodiode signal")
    a.set_xlabel("Microwave frequency", labelpad=1)
    d.finish("cell")
    d = Drawing(165)
    a = plot_area(d, 70, 17, 370, 106)
    x = np.linspace(-4, 4, 801)
    a.plot(x, transmission(x + 0.5) - transmission(x - 0.5), c=O)
    a.axhline(0, c=s.EDGE, lw=0.7)
    a.axvline(0, c=s.EDGE, lw=0.7)
    a.set(yticks=[0], xticks=[-3, 0, 3], xticklabels=["Below", r"$f_c$", "Above"])
    a.set_ylabel("Upper − lower\ntransmission")
    a.set_xlabel("Trial microwave frequency", labelpad=1)
    a.text(-2.4, -0.045, "Raise frequency", ha="center")
    a.text(2.4, 0.045, "Lower frequency", ha="center")
    d.finish("error")


def transmission(x):
    # Illustrative symmetric dip. Detuning is in units of the half width.
    return 1 - 0.1 / (1 + x * x)


def reference():
    d = Drawing(265)
    d.ax.add_patch(Rectangle((102, 25), 240, 133, fc=s.PANEL, ec=B, lw=0.8, zorder=-1))
    d.label(222, 39, "PLL  •  adjust microwave frequency", B, 10)
    d.box(45, 80, 78, 40, "Tunable\nquartz", s.CRYSTAL)
    d.arrow((84, 80), (120, 80))
    d.dot(93, 80)
    d.arrow((93, 80), (93, 12))
    d.label(45, 12, "Clock output", B, 9)
    d.label(84, 49, "$f_q$", B)
    d.box(161, 80, 82, 40, "Compare edges\npump and filter", s.PAPER, 8.5)
    d.arrow((202, 80), (251, 80), c=P)
    d.label(227, 67, r"$V_{\rm tune}$", P)
    d.box(288, 80, 74, 40, "Microwave\noscillator", s.TARGET)
    d.arrow((325, 80), (365, 80), c=O)
    d.dot(334, 80)
    d.box(237, 131, 82, 30, "Divider", s.CRYSTAL)
    d.arrow((334, 80), (334, 131), (278, 131), c=O)
    d.arrow((196, 131), (161, 131), (161, 100))
    d.label(129, 120, "Return", B, 8)
    d.box(408, 80, 86, 40, "Rubidium\ncell", s.TARGET)
    d.label(408, 12, "Pump laser")
    d.arrow((408, 22), (408, 60), c=G)
    d.arrow((408, 100), (408, 154), c=G)
    d.label(404, 125, "Transmitted\nlight", z=8, a="right")
    d.box(408, 169, 86, 28, "Photodiode", s.CRYSTAL)
    d.ax.add_patch(Rectangle((103, 192), 241, 66, fc=s.PANEL, ec=P, lw=0.8, zorder=-1))
    d.label(223, 245, "Atomic servo  •  adjust quartz frequency", P, 10)
    d.box(279, 214, 107, 28, "Subtract readings", s.PAPER, 8.5)
    d.box(156, 214, 82, 28, "Update voltage", s.PAPER, 8.5)
    d.arrow((408, 183), (408, 214), (333, 214), c=I)
    d.arrow((225, 214), (197, 214), c=P)
    d.label(211, 205, "$e$", P)
    d.arrow((115, 214), (45, 214), (45, 100), c=P)
    d.label(65, 169, "$V_q$", P, 10)
    d.arrow((237, 200), (237, 146), c=I)
    d.label(229, 175, "Alternate microwave frequencies", I, 8, "right")
    d.finish("standard")

    d = Drawing(116)
    for j, tt in enumerate(
        ["Quartz frequency", "Microwave offset", "Quartz correction"]
    ):
        d.label(5, 12 + j * 43, tt, z=8.5, a="left")
    for j, f in enumerate([-0.1, 0, 0.1]):
        x = 164 + 115 * j
        d.box(x, 12, 109, 23, f"{1e7 + f:,.1f} Hz", s.CRYSTAL, 8.6)
        d.arrow((x, 24), (x, 42))
        d.box(x, 55, 109, 24, f"{f * 683.4682611:+.2f} Hz", s.TARGET)
        d.arrow((x, 68), (x, 85), c=P)
        d.box(x, 98, 109, 24, ["Raise", "Hold", "Lower"][j], s.TRACKER)
    d.finish("correction")


def distribution():
    d = Drawing(302)
    d.box(52, 48, 92, 36, r"Reference  $f_{\rm ref}$", s.CRYSTAL)
    for j in range(2):
        y = 23 + j * 51
        d.arrow((98, 48), (119, 48), (119, y), (149, y))
        d.box(194, y, 90, 33, ["PLL  ×  $N_A$", "PLL  ×  $N_B$"][j])
        d.arrow((239, y), (301, y))
        d.box(
            376,
            y,
            149,
            33,
            [r"Clock A    $f_A=N_A f_{\rm ref}$", r"Clock B    $f_B=N_B f_{\rm ref}$"][
                j
            ],
            s.CRYSTAL,
        )
    d.label(230, 112, "Rising edges for equal nominal periods", B, 10)
    for j, t in enumerate(["Independent rates", "Shared rate", "Aligned edges"]):
        a = plot_area(d, 138, 132 + 48 * j, 310, 34)
        a.set(
            xlim=(-2, 107),
            ylim=(-0.55, 1.55),
            xticks=range(0, 101, 10),
            xticklabels=range(11),
            yticks=[1, 0],
            yticklabels=["A", "B"],
        )
        a.tick_params(labelbottom=j == 2)
        a.grid(axis="x")
        a.spines["left"].set_visible(False)
        d.label(52, 149 + 48 * j, t, z=8.4)
        x = np.arange(11) * 10
        a.vlines(x, 0.64, 1.36, color=B, lw=2)
        a.vlines(x + [1 + 0.5 * np.arange(11), 3, 0][j], -0.36, 0.36, color=O, lw=2)
        if j == 2:
            a.set_xlabel("Time in periods of clock A", labelpad=2)
    d.finish("distribution")


if __name__ == "__main__":
    with mpl.rc_context(s.RC):
        passive()
        transistor()
        simple_colpitts()
        colpitts()
        response_plots()
        phases()
        tuning()
        quartz()
        synthesis()
        atoms()
        reference()
        distribution()
