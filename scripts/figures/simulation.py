"""Simulation schematics and a Geant4 event display."""

import json

import matplotlib as mpl
import matplotlib.patheffects as pe
from matplotlib.figure import Figure
import numpy as np
from matplotlib.patches import RegularPolygon

if __package__:
    from .atar import STRIPS, arrow, canvas, strip_planes
    from .common import ROOT, save
    from .common import style as s
else:
    from atar import STRIPS, arrow, canvas, strip_planes
    from common import ROOT, save
    from common import style as s


def camera(view):
    """Orthographic basis with vertical y and beam z pointing right."""
    normal = np.array(view) / np.linalg.norm(view)
    right = np.cross([0, 1, 0], normal)
    right /= np.linalg.norm(right)
    return np.column_stack([right, np.cross(normal, right), normal])


def shell(ax, crystals, energy, basis, shades):
    """Cut away the negative-x half and draw struck crystals in front."""
    blocks = [(key, ends @ basis) for key, ends in crystals.items()]
    for key, ends in sorted(blocks, key=lambda item: (item[0] in energy, item[1][:, :, 2].mean())):
        center = ends.mean(axis=(0, 1))
        if crystals[key][:, :, 0].mean() < 0:
            assert key not in energy
            continue
        front, back = ends
        surfaces = [front, back]
        for i in range(len(front)):
            surfaces.append(np.array([front[i-1], front[i], back[i], back[i-1]]))
        for face in surfaces:
            normal = np.cross(face[1] - face[0], face[2] - face[0])
            normal *= np.sign(normal @ (face.mean(axis=0) - center))
            if normal[2] <= 0:
                continue
            normal /= np.linalg.norm(normal)
            light = normal @ [-.35, .5, .75]
            color = shades(energy[key] / max(energy.values())) if key in energy else s.PLANE
            rgb = np.array(mpl.colors.to_rgb(color)) * (.87 + .15 * light)
            ax.fill(*face[:, :2].T, fc=rgb, ec=s.EDGE, lw=.32, alpha=.86 if key in energy else 1)


def tracker(ax, dimensions, basis):
    """Silhouette and rings of the tracker envelope from the ROOT volumes."""
    r, length = dimensions["radius"], dimensions["length"]
    angle = np.linspace(0, 2 * np.pi, 100)
    for z in [-length, 0, .5*r, .85*r]:
        radius = np.sqrt(r*r - max(z, 0)**2)
        ring = np.column_stack([radius*np.cos(angle), radius*np.sin(angle),
                                np.full_like(angle, z)]) @ basis
        ax.plot(*ring[:, :2].T, color=s.MUON, lw=.45)
    axis = basis[2, :2] / np.linalg.norm(basis[2, :2])
    perp = np.array([-axis[1], axis[0]])
    cap = np.linspace(-np.pi/2, np.pi/2, 60)
    rim = -length*basis[2, :2]
    outline = np.vstack([rim - r*perp,
                         r*np.outer(np.cos(cap), axis) + r*np.outer(np.sin(cap), perp),
                         rim + r*perp])
    ax.fill(*outline.T, color=s.TRACKER, alpha=.7)
    ax.plot(*outline.T, color=s.MUON, lw=.7)


def overviews(stack, detector, event, paths, crystals, shades, halo):
    for ax, title, span, length, unit in (
        (stack, "(a)  Full ATAR", 17, 5, "mm"),
        (detector, "(b)  Detector cutaway", 440, 200, "cm"),
    ):
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10, weight="bold", pad=2)
        ax.set(xlim=(-span, span), ylim=(-.85*span, .85*span))
        start = .92*span - length
        ax.plot([start, start+length], [-.78*span]*2, color=s.INK, lw=1.2, marker="|")
        value = length if unit == "mm" else length // 10
        label(ax, start+length/2, -.68*span, f"{value} {unit}", path_effects=halo)

    for ax, basis, offset in ((stack, camera([-1, .35, .57]), [3, 0]),
                              (detector, camera([-1, -.26, -.43]), [0, 0])):
        if ax is detector:
            shell(ax, crystals, event["edep_MeV"], basis, shades)
            tracker(ax, event["tracker_mm"], basis)
        corners = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]])
        for x, y, z, half in event["sensors_mm"]:
            points = (corners*half + [x, y, z]) @ basis[:, :2] - offset
            ax.fill(*points.T, fc=s.PLANE, ec=s.EDGE, lw=.3, alpha=.48)
        for name, color in (("pion", s.PION), ("muon", s.MUON), ("positron", s.POSITRON)):
            xy = paths[name] @ basis[:, :2] - offset
            ax.plot(*xy.T, color=color, lw=1.6, path_effects=halo)
            if name != "positron" and ax is stack:
                ax.scatter(*xy[-1], color=color, s=15, lw=.5, ec=s.PAPER, zorder=4)
        if ax is detector:
            ax.scatter(*xy[-1], fc=s.PAPER, ec=s.INK, s=15, zorder=4)
    label(stack, -14, -4, r"$\pi^+$", s.PION, 12, path_effects=halo)
    label(stack, 10, 7, r"$e^+$", s.POSITRON, 12, path_effects=halo)
    label(detector, -380, 76, r"$\pi^+$", s.PION, 12, path_effects=halo)
    label(detector, 235, 190, "LYSO", path_effects=halo)
    for text, anchor, xy in (("ATAR", (0, 0), (100, -160)),
                             ("Tracker", (-65, -65), (-210, -175))):
        detector.annotate(text, anchor, xy, ha="center", va="center", path_effects=halo,
                          arrowprops=dict(arrowstyle="-", color=s.INK, lw=.8))


def simulated_event():
    """Four views of the same Geant4 steps, with independent length scales."""
    source = ROOT / "resources/figures/chapters/01_introduction/simulation/event141.json"
    event = json.loads(source.read_text())
    paths = {k: np.array(v) for k, v in event["xyz_mm"].items()}
    fig = Figure(figsize=(6.6, 6.3))
    stack, detector = [fig.add_axes([x, .565, .46, .39]) for x in (.025, .535)]
    target, calo = [fig.add_axes([x, .092, .395, .414]) for x in (.078, .59)]
    halo = [pe.withStroke(linewidth=2.8, foreground=s.PAPER)]
    for ax, title, unit, axis in (
        (target, "(c)  ATAR side view", "mm", "z"),
        (calo, "(d)  Downstream LYSO", "cm", "x"),
    ):
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=10, weight="bold", pad=8)
        ax.set_xlabel(f"${axis}$ ({unit})", labelpad=1)
        ax.set_ylabel(f"$y$ ({unit})", labelpad=1)
        ax.tick_params(length=2.5, pad=3)

    target.set(xlim=(-.6, 7.4), ylim=(-9, -1))
    for z, width, pitch, first in event["planes_mm"]:
        lo, hi = z - width / 2, z + width / 2
        target.axvspan(lo, hi, facecolor=s.PLANE, edgecolor=s.RULE, lw=.25)
        if pitch:
            edges = first + (np.arange(99) + .5) * pitch
            target.hlines(edges, lo, hi, colors=s.RULE, lw=.25)
    for name, color in (("pion", s.PION), ("muon", s.MUON), ("positron", s.POSITRON)):
        z, y = paths[name][:, [2, 1]].T
        target.plot(z, y, color=color, lw=2, path_effects=halo)
        if name != "positron":
            target.scatter(z[-1], y[-1], s=26, color=color, ec=s.PAPER, lw=.6, zorder=4)
    label(target, 1.4, -6.15, r"Incoming $\pi^+$", s.PION, path_effects=halo)
    label(target, 5, -3.8, r"$e^+$", s.POSITRON, 12, path_effects=halo)
    for name, text, xy, color in (
        ("pion", r"$\pi^+$ stop", (2, -5.25), s.PION),
        ("muon", r"$\mu^+$ stop", (5.6, -8.15), s.MUON),
    ):
        target.annotate(text, paths[name][-1, [2, 1]], xy, color=color, ha="center",
                        va="center", path_effects=halo,
                        arrowprops=dict(arrowstyle="-", color=color, shrinkB=4))

    calo.set(xlim=(-2, 14), ylim=(-1.5, 14.5))
    energy = event["edep_MeV"]
    crystals = {k: np.array(v) for k, v in event["crystals_mm"].items()}
    faces = {k: ends[0, :, :2] / 10 for k, ends in crystals.items()
             if ends[0, :, 2].mean() > 0}
    shades = mpl.colors.LinearSegmentedColormap.from_list("deposit", [s.CRYSTAL, s.BLUE])
    overviews(stack, detector, event, paths, crystals, shades, halo)
    for key, vertices in faces.items():
        fill = shades(energy[key] / max(energy.values())) if key in energy else s.PANEL
        calo.fill(*vertices.T, fc=fill, ec=s.EDGE if key in energy else s.RULE, lw=.5)
    x, y = paths["positron"][:, :2].T / 10
    calo.plot(x, y, color=s.POSITRON, lw=1.6, path_effects=halo)
    calo.scatter(x[-1], y[-1], s=24, ec=s.INK, fc=s.PAPER, zorder=4)
    calo.scatter(x[0], y[0], s=26, color=s.MUON, ec=s.PAPER, lw=.6, zorder=4)
    label(calo, 1.3, 4.7, r"$e^+$", s.POSITRON, 12, path_effects=halo)
    for key, xy in {"300075": (.6, 12.7), "300060": (11, 12),
                    "300045": (.4, 9.5), "300023": (11, 7.5)}.items():
        anchor = faces[key].mean(axis=0)
        if key == "300045":  # Keep the leader clear of the positron.
            anchor[0] -= .75
        calo.annotate(f"{energy[key]:.2f}", anchor, xy,
                      ha="center", va="center", path_effects=halo,
                      arrowprops=dict(arrowstyle="-", color=s.INK, lw=.9))
    label(calo, 9.6, 2, "Energy deposited\n" + f"{sum(energy.values()):.2f} MeV",
          path_effects=halo)
    save(fig, "simulation/event141")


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
        simulated_event()
        simulation_chain()
        challenges()
