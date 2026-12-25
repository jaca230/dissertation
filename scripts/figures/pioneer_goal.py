"""Compare the experimental ratio, Standard Model prediction and Phase-I precision goal."""

from matplotlib import rc_context
from matplotlib.figure import Figure

if __package__:
    from .common import save, style
else:
    from common import save, style

# Values are plotted as R_{e/mu} x 10^4.
r_sm = 1.23524
dr_sm = 0.00015
r_exp = 1.23270
dr_exp = 0.00230
goal_rel_precision = 1.0e-4
dr_goal = r_exp * goal_rel_precision


def main():
    fig = Figure(figsize=(4.9, 2.35), constrained_layout=True)
    ax = fig.subplots()
    ax.set(
        xlim=(1.2301, 1.2361),
        ylim=(-0.4, 2.6),
        yticks=[],
        xlabel=r"$R_{e/\mu}\times10^{4}$",
    )
    ax.grid(axis="x")
    ax.spines[["top", "right", "left"]].set_visible(False)

    # The PIONEER row shows a projected precision centered on the world average.
    rows = [
        (2, "PIENU-dominated world average", r_exp, dr_exp, style.BLUE),
        (1, "SM prediction", r_sm, dr_sm, style.ORANGE),
        (0, "PIONEER target", r_exp, dr_goal, style.PURPLE),
    ]
    for y, label, center, uncertainty, color in rows:
        ax.errorbar(
            center, y, xerr=uncertainty, fmt="o", color=color, capsize=3, ms=5, lw=1.4
        )
        ax.text(center, y + 0.17, label, ha="center", va="bottom", color=color)

    save(fig, "pioneer_goal_comparison", formats=("png", "pdf"), tight=True)


if __name__ == "__main__":
    with rc_context(style.RC):
        main()
