"""Illustrative total positron energies, decay times and topologies, without detector simulation."""

import numpy as np
from matplotlib import rc_context
from matplotlib.figure import Figure
from matplotlib.patches import Circle, FancyArrowPatch

if __package__:
    from .common import save, style
else:
    from common import save, style

# Constants in MeV and ns. These figures are pedagogical, not detector simulation.
m_pi = 139.57039
m_mu = 105.65837
m_e = 0.51099895

E_pi_to_e = (m_pi**2 + m_e**2) / (2 * m_pi)
E_michel_max = (m_mu**2 + m_e**2) / (2 * m_mu)

tau_pi_ns = 26.033
tau_mu_ns = 2196.9811
E_cut = 56.0


def michel_pdf(E):
    """Massless-electron Michel shape for an unpolarized muon at rest."""
    E = np.asarray(E)
    x = E / E_michel_max
    y = np.zeros_like(x, dtype=float)
    mask = (x >= 0) & (x <= 1)
    y[mask] = x[mask] ** 2 * (3 - 2 * x[mask])
    return y


# Print dimensions match the half-width and full-width LaTeX panels.


def panel(wide=False):
    fig = Figure(figsize=(5.75 if wide else 2.78, 1.87))
    left = 0.47 / fig.get_figwidth()
    ax = fig.add_axes([left, 0.235, 1 - left - 0.065, 0.635])
    ax.spines[["right", "top"]].set_visible(False)
    ax.tick_params(labelsize=8, width=0.65, length=2.5, pad=2)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=style.GRID, lw=0.45)
    for spine in ax.spines.values():
        spine.set_linewidth(0.65)
    return fig, ax


def energy_panel(E, michel, signal, tail=False):
    fig, ax = panel(tail)
    ax.set(
        xlim=(0, 80),
        yscale="log",
        ylim=(1e-6, 2),
        yticks=[1e-6, 1e-4, 1e-2, 1],
        xticks=range(0, 81, 10 if tail else 20),
    )
    ax.minorticks_off()
    ax.plot(E, michel, color=style.SEQUENTIAL, lw=1.25)
    ax.plot(E, signal, color=style.DIRECT, lw=1.25)
    ax.axvline(E_cut, color=style.INK, lw=0.8, ls=":")
    ax.annotate(
        rf"$E_{{\rm cut}}={E_cut:g}$ MeV",
        (E_cut, 1),
        xycoords=("data", "axes fraction"),
        xytext=(0, 3),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=8,
    )
    ax.text(9, 0.002, r"$\pi\to\mu\to e$", color=style.SEQUENTIAL, fontsize=10)
    ax.text(69, 3.6e-4, r"$\pi\to e\nu$", ha="center", color=style.DIRECT, fontsize=10)
    for x, zone in [(29, "L"), (68, "H")]:
        ax.text(x, 0.026, f"$N_{zone}$", ha="center", fontsize=10, color=style.INK)
    if tail:
        ax.fill_between(
            E,
            1e-6,
            signal,
            where=E <= E_cut,
            facecolor=style.TAIL,
            edgecolor=style.DIRECT,
            hatch="////",
            linewidth=0,
        )
        ax.annotate(
            "Signal below threshold",
            (49, 2.6e-6),
            (22, 4e-5),
            color=style.DIRECT,
            fontsize=8,
            arrowprops={"arrowstyle": "->", "color": style.DIRECT, "lw": 0.8},
        )
    ax.set_xlabel(
        ("Reconstructed " if tail else "Total ") + "positron energy (MeV)",
        fontsize=9,
        labelpad=2,
    )
    ax.set_ylabel("Intensity (arb. units)", fontsize=8, labelpad=1)
    return fig


def left_crystal_ball(E, peak, sigma, alpha, n):
    t = (E - peak) / sigma

    A = (n / alpha) ** n * np.exp(-0.5 * alpha**2)
    B = n / alpha - alpha

    y = np.empty_like(t)
    core = t > -alpha

    y[core] = np.exp(-0.5 * t[core] ** 2)
    y[~core] = A * (B - t[~core]) ** (-n)

    return y


def exponential_pdf(t, tau):
    return np.exp(-t / tau) / tau


def sequential_pion_muon_pdf(t, tau_pi, tau_mu):
    """Decay-time shape for pi -> mu -> e, ignoring detector effects."""
    return (np.exp(-t / tau_mu) - np.exp(-t / tau_pi)) / (tau_mu - tau_pi)


def ideal_energy():
    """Show the two-body peak and Michel endpoint on an illustrative log scale."""
    E = np.linspace(0, 80, 2000)
    michel = michel_pdf(E)
    michel /= michel.max()

    # A very narrow Gaussian is used only to make the monoenergetic line visible.
    sigma_line = 0.18
    pi_line = np.exp(-0.5 * ((E - E_pi_to_e) / sigma_line) ** 2)
    pi_line = 1.0e-4 * pi_line / pi_line.max()

    save(
        energy_panel(E, michel, pi_line),
        "measurement_strategy/ideal_positron_energy_spectra",
    )


def tail_correction():
    """Model signal leakage below the cut with an illustrative Crystal Ball tail."""
    E = np.linspace(0, 80, 2500)

    # Ideal Michel spectrum
    michel = michel_pdf(E)

    # Add mild illustrative detector smearing to soften the Michel endpoint.
    # This is pedagogical only and not a detector simulation.
    michel_sigma = 0.6  # MeV

    dE = E[1] - E[0]
    kernel_x = np.arange(-6 * michel_sigma, 6 * michel_sigma + dE, dE)

    kernel = np.exp(-0.5 * (kernel_x / michel_sigma) ** 2)
    kernel /= kernel.sum()

    michel = np.convolve(michel, kernel, mode="same")
    michel /= michel.max()

    # Left-sided Crystal Ball response for true pi -> e nu events.
    # Pedagogical only; not detector simulation.

    peak = E_pi_to_e
    sigma = 1
    alpha = 1
    n = 1

    pi_response = left_crystal_ball(E, peak, sigma, alpha, n)
    pi_response = 1.0e-4 * pi_response / pi_response.max()

    save(
        energy_panel(E, michel, pi_response, tail=True),
        "measurement_strategy/positron_tail_correction",
    )


def prompt_timing():
    t_prompt = np.linspace(0, 500, 1200)
    pi_prompt = np.exp(-t_prompt / tau_pi_ns)
    sequential_prompt = sequential_pion_muon_pdf(t_prompt, tau_pi_ns, tau_mu_ns)
    pi_prompt /= pi_prompt.max()
    sequential_prompt /= sequential_prompt.max()

    fig, ax = panel()
    ax.plot(t_prompt, sequential_prompt, color=style.SEQUENTIAL, lw=1.25)
    ax.plot(t_prompt, pi_prompt, color=style.DIRECT, lw=1.25)
    ax.set(xlim=(0, 500), ylim=(0, 1.08), yticks=[0, 0.25, 0.5, 0.75, 1])
    ax.text(170, 0.69, r"$\pi\to\mu\to e$", color=style.SEQUENTIAL, fontsize=10)
    ax.text(
        170,
        0.54,
        r"$\tau_\mu\simeq 2.2\,\mu\mathrm{s}$",
        color=style.SEQUENTIAL,
        fontsize=9,
    )
    ax.text(62, 0.29, r"$\pi\to e\nu$", color=style.DIRECT, fontsize=10)
    ax.text(
        62, 0.14, r"$\tau_\pi\simeq 26\,\mathrm{ns}$", color=style.DIRECT, fontsize=9
    )
    ax.set_xlabel("Time after pion stop (ns)", fontsize=9, labelpad=2)
    ax.set_ylabel("Relative intensity", fontsize=8, labelpad=1)
    save(fig, "measurement_strategy/timing_separation_prompt_view")


def long_timing():
    t_long = np.linspace(0, 10_000, 1600)
    pi_long = exponential_pdf(t_long, tau_pi_ns)
    mu_long = exponential_pdf(t_long, tau_mu_ns)

    fig = Figure(figsize=(7.2, 4.3))
    ax = fig.subplots()
    ax.semilogy(
        t_long / 1000,
        pi_long / pi_long.max(),
        color=style.PION,
        label=rf"$\pi^+$ decay, $\tau_\pi={tau_pi_ns:.1f}$ ns",
    )
    ax.semilogy(
        t_long / 1000,
        mu_long / mu_long.max(),
        color=style.MUON,
        label=r"$\mu^+$ decay, $\tau_\mu=2.197\,\mu$s",
    )
    ax.axvline(tau_pi_ns / 1000, color=style.PION, ls=":", lw=1.8)
    ax.axvline(tau_mu_ns / 1000, color=style.MUON, ls=":", lw=1.8)
    ax.text(0.42, 2e-2, r"prompt pion component", color=style.PION)
    ax.text(3.0, 4e-1, r"delayed muon component", color=style.MUON)
    ax.set_xlim(0, 10)
    ax.set_ylim(1e-6, 2)
    ax.set_xlabel(r"Time after pion stop [$\mu$s]")
    ax.set_ylabel("Normalized decay-time density")
    ax.legend(frameon=False, loc="lower right", labelcolor="linecolor")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(
        fig,
        "measurement_strategy/timing_separation_long_view",
        formats=("pdf", "png"),
        tight=True,
    )


def event_topology():
    """Compare direct and sequential decays in an idealized stopping target."""
    fig = Figure(figsize=(7.6, 3.9))
    ax = fig.subplots()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")

    def draw_arrow(start, end, color, lw=2.8):
        arrow = FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=15,
            linewidth=lw,
            color=color,
            shrinkA=2,
            shrinkB=2,
        )
        ax.add_patch(arrow)

    # Direct pion decay topology.
    y_top = 3.0
    pi_stop_top = (2.0, y_top)
    ax.add_patch(Circle(pi_stop_top, 0.13, color=style.PION, zorder=3))
    draw_arrow((0.6, y_top), pi_stop_top, style.PION, lw=2.2)
    draw_arrow(pi_stop_top, (8.8, y_top + 0.45), style.POSITRON, lw=3.0)
    ax.text(0.45, y_top + 0.35, r"incoming $\pi^+$", ha="left")
    ax.text(pi_stop_top[0], y_top - 0.43, "pion stop", ha="center")
    ax.text(
        5.7,
        y_top + 0.75,
        r"prompt $e^+$, $E\simeq69.8$ MeV",
        ha="center",
        color=style.POSITRON,
    )
    ax.text(0.35, y_top - 0.85, r"A. $\pi^+\to e^+\nu_e$", ha="left", weight="bold")

    # Sequential topology.
    y_bot = 1.25
    pi_stop_bot = (2.0, y_bot)
    mu_stop = (3.35, y_bot + 0.22)
    ax.add_patch(Circle(pi_stop_bot, 0.13, color=style.PION, zorder=3))
    ax.add_patch(Circle(mu_stop, 0.13, color=style.MUON, zorder=3))
    draw_arrow((0.6, y_bot), pi_stop_bot, style.PION, lw=2.2)
    draw_arrow(pi_stop_bot, mu_stop, style.MUON, lw=3.0)
    draw_arrow(mu_stop, (8.8, y_bot - 0.35), style.POSITRON, lw=3.0)
    ax.text(0.45, y_bot + 0.35, r"incoming $\pi^+$", ha="left")
    ax.text(pi_stop_bot[0], y_bot - 0.43, "pion stop", ha="center")
    ax.text(
        mu_stop[0] + 0.48,
        mu_stop[1] - 0.45,
        r"$\mu^+$ stop",
        ha="center",
        color=style.MUON,
    )
    ax.text(
        6.1,
        y_bot - 0.75,
        r"delayed Michel $e^+$, $E<52.8$ MeV",
        ha="center",
        color=style.POSITRON,
    )
    ax.text(2.7, y_bot + 0.71, r"short $\mu^+$ segment", ha="center", color=style.MUON)
    ax.text(
        0.35,
        y_bot - 0.95,
        r"B. $\pi^+\to\mu^+\nu_\mu$, then $\mu^+\to e^+\nu_e\bar{\nu}_\mu$",
        ha="left",
        weight="bold",
    )

    ax.text(
        9.25,
        3.45,
        "calorimeter",
        rotation=90,
        va="center",
        ha="center",
        color=style.INK,
    )
    ax.plot([9.1, 9.1], [0.45, 3.55], color=style.INK, lw=2.0)
    fig.tight_layout()
    save(
        fig,
        "measurement_strategy/event_topology_schematic",
        formats=("pdf", "png"),
        tight=True,
    )


def main():
    ideal_energy()
    tail_correction()
    prompt_timing()
    long_timing()
    event_topology()


if __name__ == "__main__":
    with rc_context(style.RC):
        main()
