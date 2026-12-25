"""Generate the two original vector schematics for the ATAR introduction."""

import numpy as np
from matplotlib.figure import Figure

if __package__:
    from .common import save, style
else:
    from common import save, style

INK, RULE = style.INK, style.RULE
PION, MUON, POSITRON = style.PION, style.MUON, style.POSITRON


def canvas(height):
    # Use points as layout coordinates at the manuscript text width.
    fig = Figure(figsize=(414 / 72, height / 72))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 414), ylim=(0, height))
    ax.axis("off")
    return ax


def arrow(ax, a, b, color=INK, width=1):
    ax.annotate(
        "",
        b,
        a,
        arrowprops={
            "arrowstyle": "-|>",
            "lw": width,
            "mutation_scale": 8,
            "color": color,
            "shrinkA": 0,
            "shrinkB": 0,
        },
    )


def planes(ax, positions, bottom, top):
    """Each shaded bar represents a silicon plane viewed edge-on."""
    for x in positions:
        ax.fill_between(
            [x - 1.45, x + 1.45],
            bottom,
            top,
            facecolor=style.PLANE,
            edgecolor=style.RULE,
            linewidth=0.35,
        )


# Schematic strip count, independent of the number in the baseline detector.
STRIPS = 16


def strip_planes(ax, positions, bottom, height):
    """A column of strip cross sections viewed along the strip length."""
    edges = np.linspace(bottom, bottom + height, STRIPS + 1)
    for x in positions:
        ax.fill_between(
            [x - 1.8, x + 1.8],
            bottom,
            bottom + height,
            facecolor=style.PLANE,
            edgecolor=style.RULE,
            linewidth=0.35,
        )
        ax.hlines(edges[1:-1], x - 1.8, x + 1.8, color=style.RULE, lw=0.35)


def scientific(value, digits):
    mantissa, exponent = f"{value:.{digits}e}".split("e")
    if int(exponent) == 0:
        return "$" + mantissa + "$"
    return "$" + mantissa + rf"\times10^{{{int(exponent)}}}$"


def topology_fractions(q):
    """q is P(muon in flight | pion in flight) in the illustrative model."""
    # PIONEER proposal Eq. (2) and p. 43. Treat all pion DIF as muonic.
    ratio, pion_dif, mu_dif = 1.2327e-4, 1e-3, 6e-6
    stopped_mu_channel = (1 - pion_dif) / (1 + ratio)
    rates = np.array(
        [
            stopped_mu_channel * ratio,
            stopped_mu_channel * (1 - mu_dif),
            pion_dif * (1 - q),
            stopped_mu_channel * mu_dif,
            pion_dif * q,
        ]
    )
    assert np.all(rates >= 0) and abs(rates.sum() - 1) < 1e-14
    return rates


def decays():
    ax = canvas(216)
    for x, title in [
        (1, "Decay sequence"),
        (115, "ATAR planes"),
        (211, "Total $E_{e^+}$"),
        (285, "Fraction"),
        (348, "Per signal"),
    ]:
        ax.text(x, 201, title, weight="bold")
    planes(ax, np.arange(120, 192, 6), 24, 192)
    for y in np.linspace(24, 192, 6):
        ax.axhline(y, lw=0.55, color=RULE)
    # Hypothetical equal conditional probability, not a measured double-DIF rate.
    rates = topology_fractions(q=6e-6)
    rows = [
        ("Direct decay", r"$\pi^+$ at rest", "69.8 MeV", 162, None, 10),
        (
            "Sequential decay",
            r"$\pi^+$ and $\mu^+$ at rest",
            "Up to 52.8 MeV",
            132,
            (150, 11),
            -9,
        ),
        (
            "Pion decay in flight",
            r"$\mu^+$ decays at rest",
            "Up to 52.8 MeV",
            126,
            (174, 10),
            -7,
        ),
        (
            "Muon decay in flight",
            r"$\pi^+$ decays at rest",
            "Can exceed\n52.8 MeV",
            144,
            (162, -9),
            10,
        ),
        (
            "Both decay in flight",
            r"$\pi^+\to\mu^+\to e^+$",
            "Can exceed\n52.8 MeV",
            132,
            (168, -9),
            10,
        ),
    ]
    for i, (title, detail, energy, x, mu, dy) in enumerate(rows):
        y = 175 - i * 33.5
        ax.text(1, y + 2, title)
        ax.text(1, y - 9, detail, fontsize=8, color=style.MUTED)
        ax.text(211, y, energy, va="center", fontsize=8.5)
        rate = scientific(rates[i], (2, 4, 0, 0, 0)[i])
        relative = scientific(rates[i] / rates[0], (0, 2, 1, 1, 1)[i])
        note = r"$\,{}^{*}$" if i == 4 else ""
        ax.text(285, y, rate + note, va="center", fontsize=9.5)
        ax.text(348, y, relative + note, va="center", fontsize=9.5)
        ax.plot([107, x], [y, y], lw=1.6, color=PION)
        points = [(x, y, PION, i in (2, 4))]
        if mu:
            end, offset = mu
            ax.plot([x, end], [y, y + offset], lw=1.8, color=MUON)
            x, y = end, y + offset
            points.append((x, y, MUON, i in (3, 4)))
        arrow(ax, (x, y), (203, 175 - i * 33.5 + dy), POSITRON, 1.5)
        for vx, vy, color, moving in points:
            ax.plot(
                vx, vy, "o", ms=5, mec=color, mfc="white" if moving else color, zorder=5
            )
    for x, color, label in [
        (4, PION, r"$\pi^+$"),
        (56, MUON, r"$\mu^+$"),
        (108, POSITRON, r"$e^+$"),
    ]:
        ax.plot(
            [x, x + 15],
            [10, 10],
            color=color,
            lw=1.7,
        )
        ax.text(x + 19, 10, label, va="center", fontsize=10)
    for x, fill, label in [
        (172, INK, "Decay at rest"),
        (280, "white", "Decay in flight"),
    ]:
        ax.plot(x, 10, "o", ms=5, mec=INK, mfc=fill)
        ax.text(x + 8, 10, label, va="center")
    save(ax.figure, "atar/decay_topologies")


def reconstruction():
    # Time windows and orthogonal views inspired by piM1 demo 2026 eLog 331,
    # p. 23. Synthetic traces and geometry, independent of the demonstrator.
    ax = canvas(280)
    rng = np.random.default_rng(14)
    for x, y, title in [
        (0, 267, "(a)  Strip waveforms"),
        (216, 267, "(b)  Calibrated hits"),
        (0, 122, "(c)  Tracklet fits"),
        (216, 122, "(d)  Event topology"),
    ]:
        ax.text(x + 1, y, title, weight="bold")
        ax.plot([x, x + 198], [y - 5, y - 5], color=RULE, lw=0.8)

    for t, label in zip([54, 111, 168], [r"$t_\pi$", r"$t_\mu$", r"$t_e$"]):
        ax.fill_between([t - 21, t + 24], 150, 244, color=style.PANEL)
        ax.text(t, 249, label, ha="center", fontsize=10)
        ax.plot([t, t], [150, 244], ls=":", lw=0.6, color=style.EDGE)
    traces = [
        ("X_9", [10, 0, 0]),
        ("Y_{10}", [11, 0, 0]),
        ("X_{11}", [11, 6, 0]),
        ("X_{17}", [0, 11, 6]),
        ("Y_{18}", [0, 0, 5]),
        ("X_{21}", [0, 0, 4]),
    ]
    for i, (label, amplitudes) in enumerate(traces):
        y = 231 - 15 * i
        ax.text(25, y + 1, "$" + label + "$", ha="right", fontsize=8.5)
        for j, height in enumerate(amplitudes):
            x = np.linspace(-21, 24, 100)
            u = np.maximum(0, 1 + x / 4.2)
            signal = height * (u * np.exp(1 - u)) ** 2 + rng.normal(0, 0.23, x.size)
            ax.plot(54 + 57 * j + x, y + signal, lw=0.72, color=INK)
    arrow(ax, (33, 147), (193, 147), width=0.6)
    for x in (82, 139):
        for shift in (-1.4, 1.4):
            ax.plot([x + shift - 1, x + shift + 1], [144, 150], color="white", lw=2)
            ax.plot([x + shift - 1, x + shift + 1], [144, 150], color=INK, lw=0.55)
    ax.text(110, 135, "Time", fontsize=8, ha="center")

    # Endpoints in (plane, x, y). Alternate planes sample one coordinate.
    tracks = [
        ((1, 66, 44), (11, 68, 54), PION),
        ((11, 68, 54), (17, 36, 76), MUON),
        ((17, 36, 76), (27, 66, 34), POSITRON),
        ((21, 48, 59.2), (27, 92, 62), style.SECONDARY),
        ((1, 40, 16), (11, 12, 28), style.MUTED),
    ]
    for view, bottom in [(1, 207), (2, 153)]:
        ax.text(221, bottom + 20, "$x$" if view == 1 else "$y$", fontsize=11)
        strip_planes(ax, 230 + 6.6 * np.arange(view, 28, 2), bottom, 44)
    ax.text(320, 134, "Plane number", ha="center", fontsize=8)
    for origin in (14, 230):
        strip_planes(ax, origin + 6.6 * np.arange(1, 28, 2), 25, 85)
        ax.text(origin - 9, 70, "$x$", fontsize=11)
        ax.text(origin + 93, 3, "Plane number", ha="center", fontsize=8)
    for k in [1, 5, 9, 13, 17, 21, 25]:
        for origin, y in [(14, 15), (230, 15), (230, 144)]:
            ax.text(origin + 6.6 * k, y, str(k), ha="center", fontsize=7)

    def projected(x):
        return 25 + 0.85 * x

    for i, (a, b, color) in enumerate(tracks):
        for view, bottom in [(1, 207), (2, 153)]:
            k = np.arange(a[0] + view - 1, b[0] + 1, 2)
            crossing = np.interp(k, [a[0], b[0]], [a[view], b[view]])
            pitch = 100 / STRIPS
            data = (np.floor(crossing / pitch) + 0.5) * pitch
            ax.scatter(230 + 6.6 * k, bottom + 0.44 * data, s=11, color=INK, zorder=4)
            if view == 1:
                ax.scatter(
                    14 + 6.6 * k,
                    projected(data),
                    s=14,
                    marker="o",
                    color=color,
                    zorder=4,
                )
                fit = np.polyval(np.polyfit(k, data, 1), k)
                ax.plot(14 + 6.6 * k, projected(fit), lw=1, color=color)
        start = (230 + 6.6 * a[0], projected(a[1]))
        end = (230 + 6.6 * b[0], projected(b[1]))
        if i < 2:
            ax.plot(*zip(start, end), color=color, lw=1.65)
            ax.plot(*end, "o", ms=4.5, color=color, zorder=5)
            label = (r"$\pi^+$ stop", r"$\mu^+$ stop")[i]
            ax.annotate(
                label,
                end,
                xytext=(0, 14 if i == 0 else -14),
                textcoords="offset points",
                ha="center",
                va="center",
                color=color,
                fontsize=8.5,
                arrowprops={
                    "arrowstyle": "-",
                    "color": color,
                    "lw": 0.65,
                    "shrinkA": 0,
                    "shrinkB": 3,
                },
            )
        else:
            arrow(ax, start, end, color, 1.45)
    for x, y, label, color in [
        (398, 64, r"$e^+$", POSITRON),
        (379, 97, r"$e^-$", tracks[3][2]),
        (261, 29, "Other track", tracks[4][2]),
    ]:
        ax.text(x, y, label, ha="center", color=color, fontsize=8.5)
    save(ax.figure, "atar/reconstruction")


if __name__ == "__main__":
    from matplotlib import rc_context

    with rc_context(style.RC):
        decays()
        reconstruction()
