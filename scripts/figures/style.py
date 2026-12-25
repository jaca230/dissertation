"""Shared print theme for the dissertation's Python figures."""

from cycler import cycler

# Use semantic names in generators. Use position and direct labels as non-color cues.
INK = "#1D3040"
MUTED = "#495F70"
EDGE = "#647F90"
RULE = "#ADBFCA"
GRID = "#DCE5EB"
PANEL = "#F1F5F8"
PAPER = "#FFFFFF"

BLUE = "#00649B"
ORANGE = "#A94300"
PURPLE = "#552469"
GOLD = "#805700"

PION = DIRECT = ORANGE
MUON = PURPLE
POSITRON = SEQUENTIAL = BLUE
PHOTON = SECONDARY = GOLD
CRYSTAL = "#CDE4F4"
TRACKER = "#DCD4EB"
TARGET = "#F8DEC6"
PLANE = "#E5EEF4"
TAIL = "#FAE6D4"

SERIES = (BLUE, ORANGE, PURPLE, GOLD, MUTED)
# Optional alternatives for overlapping series, never automatic.
MARKERS = ("o", "s", "^", "D", "v")
LINES = ("-", "--", "-.", ":", (0, (5, 2, 1, 2, 1, 2)))
RC = {
    "font.family": "DejaVu Serif",
    "font.size": 9,
    "mathtext.fontset": "stix",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "figure.dpi": 140,
    "savefig.dpi": 300,
    "figure.facecolor": PAPER,
    "axes.facecolor": PAPER,
    "axes.edgecolor": INK,
    "axes.labelcolor": INK,
    "axes.linewidth": 0.7,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "legend.frameon": False,
    "grid.color": GRID,
    "grid.linewidth": 0.5,
    "lines.linewidth": 1.4,
    "axes.prop_cycle": cycler(color=SERIES),
    "image.cmap": "cividis",
}
