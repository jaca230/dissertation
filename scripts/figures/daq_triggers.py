"""Draw the four schematic Phase-I trigger classes and illustrative readout windows."""

from matplotlib import rc_context
from matplotlib.figure import Figure
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Rectangle, Wedge

if __package__:
    from .common import save, style
else:
    from common import save, style

COLORS = {
    "ink": style.INK,
    "muted": style.MUTED,
    "light": style.PANEL,
    "window": style.PLANE,
    "window_edge": style.EDGE,
    "atar": style.TARGET,
    "tracker": style.PURPLE,
    "calo": style.CRYSTAL,
    "shower": style.BLUE,
}


def setup_panel(ax, title, rate_text=None):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title(title, loc="left", fontsize=10.5, weight="bold", pad=4)
    if rate_text:
        ax.text(
            0.94,
            1.02,
            rate_text,
            ha="right",
            va="bottom",
            transform=ax.transAxes,
            fontsize=7.5,
            color=COLORS["muted"],
        )


def draw_readout_window(ax, start_label="-300 ns", stop_label="700 ns", narrow=False):
    """Show example windows relative to the pion stop, not a trigger configuration."""
    x0, x1 = (3.55, 6.15) if narrow else (1.25, 8.90)
    y_axis = 0.28
    y_bar = 0.70
    h_bar = 0.34

    ax.plot([1.25, 8.90], [y_axis, y_axis], color=style.INK, lw=0.9)
    ax.add_patch(
        Rectangle(
            (x0, y_bar),
            x1 - x0,
            h_bar,
            facecolor=COLORS["window"],
            edgecolor=COLORS["window_edge"],
            lw=0.8,
        )
    )
    ax.text(
        (x0 + x1) / 2,
        y_bar + h_bar / 2,
        "Readout window",
        ha="center",
        va="center",
        fontsize=7.4,
        color=style.INK,
    )
    ax.text(
        x0,
        y_axis - 0.22,
        start_label,
        ha="center",
        va="top",
        fontsize=6.8,
        color=style.INK,
    )
    ax.text(
        x1,
        y_axis - 0.22,
        stop_label,
        ha="center",
        va="top",
        fontsize=6.8,
        color=style.INK,
    )


def draw_atar(ax, center=(4.15, 3.55), size=0.95, label=True, highlight=False):
    x, y = center
    lw = 1.8 if highlight else 1.0
    ax.add_patch(
        Rectangle(
            (x - size / 2, y - size / 2),
            size,
            size,
            facecolor=COLORS["atar"],
            edgecolor=style.INK,
            lw=lw,
        )
    )
    ax.text(x, y + 0.18, "ATAR", ha="center", va="center", fontsize=7.5, weight="bold")
    ax.scatter(
        [x],
        [y - 0.14],
        marker="*",
        s=78 if highlight else 72,
        color=style.PION,
        zorder=5,
    )
    if highlight:
        ax.add_patch(
            Rectangle(
                (x - size / 2 - 0.10, y - size / 2 - 0.10),
                size + 0.20,
                size + 0.20,
                facecolor="none",
                edgecolor=style.INK,
                lw=1.0,
                ls=(0, (3, 2)),
            )
        )
    if label:
        ax.text(x, y - 0.88, r"$\pi^+$ stop", ha="center", va="top", fontsize=7.3)


def draw_incoming_pion(ax, end=(3.62, 3.55)):
    ax.add_patch(
        FancyArrowPatch(
            (1.0, end[1] + 0.55),
            end,
            arrowstyle="-|>",
            mutation_scale=11,
            lw=1.25,
            color=style.PION,
        )
    )
    ax.text(
        1.15, end[1] + 0.78, r"incoming $\pi^+$", ha="left", va="bottom", fontsize=7.4
    )


def draw_calo(ax, center=(4.15, 3.55), radius=2.45, theta1=-62, theta2=62, label=True):
    ax.add_patch(
        Wedge(
            center,
            radius,
            theta1,
            theta2,
            width=0.42,
            facecolor=COLORS["calo"],
            edgecolor=style.INK,
            lw=1.0,
            alpha=0.9,
        )
    )
    if label:
        ax.text(
            center[0] + radius + 0.35,
            center[1],
            "CALO",
            ha="left",
            va="center",
            fontsize=7.7,
            weight="bold",
        )


def draw_tracker(ax, center=(4.15, 3.55), label=True):
    for r in (1.05, 1.28, 1.51):
        ax.add_patch(
            Arc(center, 2 * r, 2 * r, theta1=-58, theta2=58, color=style.PURPLE, lw=1.1)
        )
    if label:
        ax.text(
            center[0] + 1.20,
            center[1] + 1.62,
            "tracker",
            ha="center",
            va="bottom",
            fontsize=7.4,
            color=style.INK,
        )


def draw_positron(ax, start=(4.55, 3.65), end=(6.25, 4.1), label=None, lw=1.25):
    ax.add_patch(
        FancyArrowPatch(
            start, end, arrowstyle="-|>", mutation_scale=11, lw=lw, color=style.POSITRON
        )
    )
    if label:
        ax.text(
            (start[0] + end[0]) / 2 + 0.1,
            (start[1] + end[1]) / 2 + 0.25,
            label,
            ha="center",
            va="bottom",
            fontsize=7.3,
            bbox={"fc": style.PAPER, "ec": "none", "pad": 0.6},
        )


def draw_shower(ax, x=6.55, y=4.2, high=True, highlight=False):
    scales = [0.28, 0.20, 0.14, 0.09] if high else [0.20, 0.14, 0.09]
    offsets = [(0, 0), (0.20, 0.14), (0.18, -0.16), (-0.15, 0.02)]
    for s, (dx, dy) in zip(scales, offsets):
        ax.add_patch(
            Circle(
                (x + dx, y + dy),
                s,
                facecolor="white",
                edgecolor=COLORS["shower"],
                lw=1.3 if highlight else 1.0,
                alpha=0.95,
            )
        )
    if highlight:
        ax.add_patch(
            Circle(
                (x + 0.08, y + 0.02),
                0.58,
                facecolor="none",
                edgecolor=style.INK,
                lw=1.0,
                ls=(0, (3, 2)),
            )
        )
    ax.text(
        x + 0.62,
        y + 0.30,
        "high energy" if high else "low energy",
        ha="left",
        va="center",
        fontsize=7.2,
        color=style.INK,
        bbox={"boxstyle": "round,pad=0.10", "fc": "white", "ec": "none", "alpha": 0.80},
    )


def draw_tracker_hits(ax, highlight=False):
    hits = [(5.00, 3.78), (5.26, 3.85), (5.53, 3.92)]
    for x, y in hits:
        ax.add_patch(
            Circle(
                (x, y),
                0.08 if highlight else 0.07,
                facecolor=style.INK,
                edgecolor="none",
                zorder=6,
            )
        )
    if highlight:
        ax.add_patch(
            Rectangle(
                (4.84, 3.66),
                0.90,
                0.38,
                facecolor="none",
                edgecolor=style.INK,
                lw=1.0,
                ls=(0, (3, 2)),
            )
        )
    ax.text(
        5.86,
        4.60,
        "charged-particle hits",
        ha="center",
        va="bottom",
        fontsize=7.3,
        bbox={"boxstyle": "round,pad=0.10", "fc": "white", "ec": "none", "alpha": 0.80},
    )


def panel_pi(ax):
    setup_panel(ax, "PI trigger", "prescaled")
    draw_atar(ax, highlight=True)
    draw_incoming_pion(ax)
    draw_readout_window(ax)


def panel_caloh(ax):
    setup_panel(ax, "CaloH trigger", "unprescaled")
    draw_calo(ax)
    draw_atar(ax)
    draw_incoming_pion(ax)
    draw_positron(ax, label=r"$e^+$")
    draw_shower(ax, high=True, highlight=True)
    draw_readout_window(ax)


def panel_track(ax):
    setup_panel(ax, "TRACK trigger", "prescaled")
    draw_tracker(ax)
    draw_atar(ax)
    draw_incoming_pion(ax)
    draw_positron(ax, end=(6.0, 4.0), label=r"$e^+$")
    draw_tracker_hits(ax, highlight=True)
    draw_readout_window(ax)


def panel_prompt(ax):
    setup_panel(ax, "PROMPT trigger", "unprescaled")
    draw_calo(ax)
    draw_tracker(ax, label=False)
    draw_atar(ax)
    draw_incoming_pion(ax)
    draw_positron(ax, end=(6.1, 3.85), label=r"early $e^+$")
    draw_shower(ax, x=6.38, y=3.86, high=False, highlight=True)
    draw_readout_window(ax, start_label="-5 ns", stop_label="40 ns", narrow=True)


PANELS = [
    ("trigger_pi_minimum_bias", panel_pi),
    ("trigger_caloh_high_energy", panel_caloh),
    ("trigger_track_normalization", panel_track),
    ("trigger_prompt_tail", panel_prompt),
]


def main():
    menu = Figure(figsize=(9.0, 5.9), constrained_layout=True)
    axes = menu.subplots(2, 2)
    for ax, (name, draw) in zip(axes.flat, PANELS, strict=True):
        draw(ax)
        single = Figure(figsize=(5.2, 2.85), constrained_layout=True)
        draw(single.subplots())
        save(single, "daq_triggers/" + name, formats=("pdf", "png"), tight=True)
    save(
        menu,
        "daq_triggers/pioneer_phase1_trigger_menu",
        formats=("pdf", "png"),
        tight=True,
    )


if __name__ == "__main__":
    with rc_context(style.RC):
        main()
