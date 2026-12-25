"""Draw the DAQ layers with and without conceptual data and control links."""

from matplotlib import rc_context
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

if __package__:
    from .common import save, style
else:
    from common import save, style


def draw_architecture(with_arrows=True):
    """Coordinates in points. Solid links carry data, dashed links carry control."""
    fig = Figure(figsize=(6.45, 5.1))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 464), ylim=(0, 367))
    ax.axis("off")

    def box(x, y, width, text, fill=style.PAPER, stack=False):
        for d in [4, 2, 0] if stack else [0]:
            ax.add_patch(
                Rectangle(
                    (x - width / 2 + d, y - 12 + d),
                    width,
                    24,
                    fc=fill,
                    ec=style.EDGE,
                    lw=0.75,
                    zorder=2,
                )
            )
        ax.text(
            x,
            y,
            text,
            ha="center",
            va="center",
            fontsize=8.6,
            weight="bold" if width > 150 else "normal",
            zorder=4,
        )

    def link(points, width=0.95, control=False):
        if not with_arrows:
            return
        color = style.ORANGE if control else style.BLUE
        line = (0, (3, 2)) if control else "-"
        if len(points) > 2:
            ax.plot(
                *zip(*points[:-1]),
                color=color,
                lw=width,
                ls=line,
                zorder=2.2 if control else 1.9,
            )
        ax.annotate(
            "",
            points[-1],
            points[-2],
            arrowprops={
                "arrowstyle": "-|>",
                "mutation_scale": 8,
                "color": color,
                "lw": width,
                "ls": line,
                "shrinkA": 0,
                "shrinkB": 0,
            },
        )

    if with_arrows:
        for x, label, width, control in [
            (4, "Detector data", 1, False),
            (113, "Larger data volume", 2.5, False),
            (255, "Trigger, timing and control", 1, True),
        ]:
            link([(x, 358), (x + 26, 358)], width, control)
            ax.text(x + 31, 358, label, va="center", fontsize=8.5)
    for y, height, label in [
        (244, 98, "Hardware\nand trigger"),
        (138, 94, "Frontend\nreadout"),
        (63, 60, "Backend\nevent building"),
        (3, 45, "Analysis\nand storage"),
    ]:
        ax.add_patch(
            Rectangle(
                (1, y), 462, height, fc=style.PANEL, ec=style.RULE, lw=0.5, zorder=0
            )
        )
        ax.text(7, y + height / 2, label, va="center", fontsize=8.4, weight="bold")
    channels = [
        (135, "Auxiliary detectors", "Auxiliary", style.PAPER, 1),
        (266, "Active target", "ATAR", style.TARGET, 1.6),
        (397, "Calorimeter", "CALO", style.CRYSTAL, 2.4),
    ]
    box(266, 270, 196, "Trigger processing and timing (FPGA)", style.TRACKER)
    box(
        266,
        93,
        210,
        "Event builder and run control\nComplete event records",
        style.PLANE,
    )
    for x, detector, name, fill, width in channels:
        box(x, 318, 110, detector, fill)
        box(
            x,
            208,
            110,
            name + " frontends\n" + ("CPU / GPU" if name == "CALO" else "CPU"),
            stack=True,
        )
        box(x, 158, 96, "Event fragments", stack=True)
        # Data bypass the trigger processor. The middle branch exits to its right.
        route = x if name != "ATAR" else 375
        link(
            [(x, 306), (x, 299), (route, 299), (route, 239), (x, 239), (x, 224)]
            if x != route
            else [(x, 306), (x, 224)],
            width,
        )
        port = 266 + (x - 266) * 0.56
        side = 20 if name == "Auxiliary" else -17
        if name == "CALO" and with_arrows:
            # A white break at each crossing distinguishes unrelated links.
            for y in (291, 250):
                ax.plot([375, 375], [y - 2, y + 2], color=style.PANEL, lw=3, zorder=2.1)
        link([(x + side, 306), (x + side, 291), (port, 291), (port, 282)], control=True)
        link([(port, 258), (port, 250), (x + side, 250), (x + side, 224)], control=True)
        link([(x, 196), (x, 174)], width)
        link([(x, 146), (x, 131), (port, 131), (port, 105)], width)

    for x, label, width in [
        (135, "Online data quality\nmonitoring", 1),
        (266, "Nearline analysis\nand ROOT products", 1.2),
        (397, "Storage and archive", 2.3),
    ]:
        box(x, 25, 110, label)
        port = 266 + (x - 266) * 0.56
        link([(port, 81), (port, 55), (x, 55), (x, 37)], width)
    return fig


def main():
    for arrows, suffix in [(True, ""), (False, "_no_arrows")]:
        fig = draw_architecture(arrows)
        save(
            fig,
            "daq_architecture/daq_layered_architecture" + suffix,
            formats=("pdf", "png"),
            tight=True,
        )


if __name__ == "__main__":
    with rc_context(style.RC):
        main()
