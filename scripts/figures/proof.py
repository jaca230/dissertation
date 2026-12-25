"""Draw a print and color-vision proof. Run with python -m scripts.figures.proof."""

import numpy as np
from matplotlib import rc_context
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure

if __package__:
    from .common import ROOT, style
else:
    from common import ROOT, style


def luminance(rgb):
    """Relative luminance of sRGB triples in [0, 1]."""
    rgb = np.asarray(rgb)
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return linear @ np.array([0.2126, 0.7152, 0.0722])


def samples(rgb):
    yield "Original", rgb
    y = luminance(rgb)
    gray = np.where(y <= 0.0031308, 12.92 * y, 1.055 * y ** (1 / 2.4) - 0.055)
    yield "Grayscale", np.repeat(gray[:, None], 3, axis=1)
    try:
        from colorspacious import cspace_convert
    except ImportError:
        print("Install colorspacious for the three additional simulations.")
        return
    for label, kind in [
        ("Protanopia", "protanomaly"),
        ("Deuteranopia", "deuteranomaly"),
        ("Tritanopia", "tritanomaly"),
    ]:
        model = {"name": "sRGB1+CVD", "cvd_type": kind, "severity": 100}
        yield label, np.clip(cspace_convert(rgb, model, "sRGB1"), 0, 1)


def main():
    rgb = np.array([to_rgb(c) for c in style.SERIES])
    rows = list(samples(rgb))
    fig = Figure(figsize=(8, 1.45 + len(rows) * 0.75))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 7), ylim=(-0.6, len(rows) + 1.35))
    ax.axis("off")
    ax.text(
        0.16,
        len(rows) + 0.83,
        "Dissertation figure palette",
        weight="bold",
        fontsize=15,
    )
    ax.text(
        0.16,
        len(rows) + 0.42,
        "Numbers give contrast against white. Position identifies each color across views.",
    )
    for i, color in enumerate(style.SERIES):
        ax.text(2 + i, len(rows) - 0.15, color, ha="center", fontsize=9, weight="bold")
    for j, (label, colors) in enumerate(rows):
        y = len(rows) - 0.82 - j
        contrast = 1.05 / (0.05 + luminance(colors))
        print(f"{label}: minimum contrast {min(contrast):.2f} to 1")
        ax.text(0.16, y - 0.08, label, va="center")
        for i, color in enumerate(colors):
            ax.plot(
                [1.64 + i, 2 + i, 2.36 + i],
                [y] * 3,
                color=color,
                marker="o",
                markevery=[1],
                ls="-",
                lw=1.6,
            )
            ax.text(2 + i, y - 0.38, f"{contrast[i]:.1f} : 1", ha="center", color=color)
    out = ROOT / "build/figure-palette.pdf"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, metadata={"CreationDate": None})


if __name__ == "__main__":
    with rc_context(style.RC):
        main()
