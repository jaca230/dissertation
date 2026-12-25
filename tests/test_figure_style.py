import numpy as np
from matplotlib.colors import to_rgb

from scripts.figures import style
from scripts.figures.proof import luminance, samples


def test_text_and_plot_contrast():
    colors = np.array([to_rgb(c) for c in (*style.SERIES, style.INK)])
    for name, rgb in samples(colors):
        assert np.all(1.05 / (luminance(rgb) + 0.05) >= 4.5), name
    for fill in (style.CRYSTAL, style.TARGET, style.TRACKER, style.PANEL, style.PLANE):
        assert (luminance(to_rgb(fill)) + 0.05) / (
            luminance(to_rgb(style.INK)) + 0.05
        ) >= 4.5


def test_independent_series_encodings():
    for options in (style.MARKERS, style.LINES):
        assert len(set(options)) == len(options) == len(style.SERIES)
