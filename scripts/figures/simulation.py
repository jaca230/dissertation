"""Schematic simulation and ATAR event displays. All hits are illustrative."""

import matplotlib as mpl
import numpy as np
from matplotlib.patches import RegularPolygon

if __package__:
    from .atar import STRIPS, arrow, canvas, strip_planes
    from .common import save
    from .common import style as s
else:
    from atar import STRIPS, arrow, canvas, strip_planes
    from common import save
    from common import style as s


def label(ax, x, y, text, color=s.INK, size=8.5, **kwargs):
    ax.text(x, y, text, fontsize=size, va="center", ha="center", color=color, **kwargs)


def band(ax, y, text):
    ax.axhspan(y - 8, y + 8, color=s.PANEL)
    label(ax, 207, y, text, weight="bold")


def hit(ax, x, y, color, area=14):
    ax.scatter(x, y, s=area, color=color, zorder=5, linewidths=0)


def atar_view(ax, x, stage):
    """A single x projection of the direct decay, repeated across stages."""
    planes = x + np.arange(-60, 61, 10)
    strip_planes(ax, planes, 153, 56)
    y = 153 + (np.array([4] * 6 + [6, 7, 8, 10, 11, 12, 14]) + 0.5) * 56 / STRIPS
    vertex = planes[5], y[5]
    if stage != 1:
        ax.plot([x - 66, vertex[0]], [vertex[1]] * 2, color=s.PION, lw=1.55)
        arrow(ax, vertex, (x + 65, 205), s.POSITRON, 1.45)
    if stage == 0:
        hit(ax, *vertex, s.PION, 24)
        label(ax, x - 47, 181, r"$\pi^+$", s.PION, 11)
        label(ax, x + 21, 199, r"$e^+$", s.POSITRON, 11)
    else:
        for i, (px, py) in enumerate(zip(planes, y)):
            color = s.INK if stage == 1 else (s.PION if i <= 5 else s.POSITRON)
            hit(ax, px, py, color, [10, 12, 14, 16, 20, 42][i] if i <= 5 else 9)
    if stage == 2:
        ax.annotate(
            "Pion stop",
            vertex,
            (x - 53, 194),
            color=s.PION,
            fontsize=8,
            arrowprops={"arrowstyle": "-", "color": s.PION, "lw": 0.65, "shrinkB": 4},
        )


def crystal_view(ax, x, stage):
    """Independent face-on view. Highlight a connected patch and its centroid."""
    # Axial coordinates in a local hexagonal tiling. Arbitrary shower weights.
    weights = {(0, 0): 22, (1, 0): 11, (0, 1): 7, (-1, 1): 3, (1, -1): 5, (0, -1): 2}
    rng = np.random.default_rng(31)
    radius = 8.1
    centers = []
    for q in range(-3, 4):
        for r in range(-2, 3):
            if abs(q + r / 2) > 3:
                continue
            center = np.array(
                [x + np.sqrt(3) * radius * (q + r / 2), 73 + 1.5 * radius * r]
            )
            w = weights.get((q, r), 0)
            fill = s.PANEL
            if w and stage:
                fill = s.BLUE if w > 12 else "#7EAFCE" if w > 5 else s.CRYSTAL
            ax.add_patch(
                RegularPolygon(
                    center, 6, radius=radius, facecolor=fill, edgecolor=s.RULE, lw=0.55
                )
            )
            if not w:
                continue
            centers.append((center, w))
            if stage == 0:
                offsets = rng.uniform(-4.4, 4.4, (w, 2))
                hit(ax, *(center + offsets).T, s.POSITRON, 3)
            if stage == 2:
                # Draw only edges bordering a non-member crystal.
                for j, (dq, dr) in enumerate(
                    [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
                ):
                    if (q + dq, r + dr) not in weights:
                        angles = np.pi / 3 * j + np.array([-1, 1]) * np.pi / 6
                        ax.plot(
                            *(
                                center[:, None]
                                + radius * np.array([np.cos(angles), np.sin(angles)])
                            ),
                            color=s.INK,
                            lw=1.35,
                            zorder=4,
                        )
    if stage == 2:
        centroid = np.average(
            [p for p, w in centers], axis=0, weights=[w for p, w in centers]
        )
        for width, color in [(3.3, s.PAPER), (1.4, s.INK)]:
            ax.plot(*centroid, "+", ms=10, mew=width, color=color, zorder=6)


def simulation_chain():
    ax = canvas(267)
    band(ax, 225, "ATAR  ·  Side view")
    band(ax, 121, "LYSO  ·  Front view")
    for x in (137, 277):
        ax.vlines(x, 16, 244, color=s.EDGE, lw=0.75)
        arrow(ax, (x - 10, 253), (x + 10, 253), s.MUTED, 0.85)
    for i, (title, engine, target, calo) in enumerate(
        [
            ("Monte Carlo", "Geant4", "Particle paths", "Shower deposits"),
            ("Detector response", "Gaudi", "Strip hits", "Crystal energies"),
            ("Reconstruction", "Gaudi", "Fitted tracks", "Cluster and centroid"),
        ]
    ):
        x = 67 + 140 * i
        label(ax, x, 255, title, size=9.5, weight="bold")
        label(ax, x, 242, engine, s.MUTED)
        atar_view(ax, x, i)
        label(ax, x, 142, target)
        crystal_view(ax, x, i)
        label(ax, x, 23, calo)
    label(
        ax,
        207,
        7,
        "Same decay in both views  ·  Independent spatial scales",
        s.MUTED,
        8,
    )
    save(ax.figure, "simulation/chain", formats=("pdf", "png"))


def challenges():
    """Three separate ATAR examples in the same strip projection."""
    ax = canvas(120)
    for x, title in [
        (0, "(a)  Pion stop"),
        (141, "(b)  Positron direction"),
        (282, "(c)  Muon tag"),
    ]:
        ax.text(x + 1, 108, title, weight="bold")
        ax.hlines(102, x, x + 132, color=s.RULE, lw=0.8)
        strip_planes(ax, x + 6 + 10 * np.arange(13), 9, 84)

    def track(origin, rows, color, outgoing=False):
        z = origin + 10 * np.arange(len(rows))
        x = 9 + (np.asarray(rows) + 0.5) * 84 / STRIPS
        hit(ax, z, x, color, 15)
        if outgoing:
            slope, intercept = np.polyfit(z, x, 1)
            arrow(
                ax,
                (z[0], x[0]),
                (z[-1] + 12, slope * (z[-1] + 12) + intercept),
                color,
                1.5,
            )
        else:
            ax.plot(z, x, color=color, lw=1.4)
            hit(ax, z[-1], x[-1], color, 35)

    track(6, [4, 4, 5, 5, 6, 6, 7, 8, 9], s.PION)
    label(ax, 24, 47, r"$\pi^+$", s.PION, 11)
    label(ax, 89, 74, r"$\pi^+$ stop", s.PION)
    track(157, [3, 4, 5, 6, 7, 8, 9, 9, 11, 12], s.POSITRON, True)
    label(ax, 222, 78, r"$e^+$", s.POSITRON, 12)
    track(288, [10, 10, 10, 10, 10, 10], s.PION)
    track(338, [10, 8, 6, 4], s.MUON)
    track(368, [4, 7, 9, 11], s.POSITRON, True)
    hit(ax, 338, 9 + 10.5 * 84 / STRIPS, s.PION, 35)
    hit(ax, 368, 9 + 4.5 * 84 / STRIPS, s.MUON, 35)
    label(ax, 321, 79, r"$\pi^+$", s.PION, 11)
    label(ax, 339, 34, r"$\mu^+$", s.MUON, 11)
    label(ax, 380, 79, r"$e^+$", s.POSITRON, 11)
    save(ax.figure, "simulation/challenges", formats=("pdf", "png"))


if __name__ == "__main__":
    with mpl.rc_context(s.RC):
        simulation_chain()
        challenges()
