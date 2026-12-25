# Dissertation figure style

Use `scripts/figures/style.py` as the palette and typography source for plots
and diagrams. Keep the visual meaning of a color consistent within each
kind of figure. Leave archival images, scientific renderings with a color
scale and collaborator graphics intact. Preserve their legends and credit.

## Choose a visual encoding

| Meaning | Style constant | Second cue |
|---|---|---|
| Pion | PION | Incoming path and labeled endpoint |
| Muon | MUON | Solid segment between stops, stop label |
| Positron | POSITRON | Outgoing arrow with particle label |
| Photon or secondary | PHOTON or SECONDARY | Wavy line or distinct marker with label |
| Direct decay spectrum | DIRECT | Solid line and direct label |
| Sequential spectrum | SEQUENTIAL | Solid line and direct label |
| Energy threshold | INK | Dotted vertical line labeled at the cut |
| Leaked signal | TAIL with DIRECT outline | Hatch and annotation |
| Target, tracking, calorimeter | TARGET, TRACKER, CRYSTAL | Geometry and text labels |
| DAQ data and control | BLUE, ORANGE | Solid data arrows, dashed control arrows |

Use solid trajectories and spectra by default. Identify particles by their
paths, endpoints and labels. Separate rows and panels often provide enough
information to distinguish series in grayscale. Use the same circular
marker for similar hits or estimates. Reserve different markers or line
patterns for curves that nearly coincide or for a specific meaning explained
in the figure. For example, open and filled vertices distinguish decay in
flight from decay at rest. Never use dashes just to mark a muon.

Label uncertainty conventions and distinguish projected
precision from a measured value. Use `cividis` for continuous nonnegative
quantities with a labeled colorbar. Keep comparable panels on one scale.
Avoid red versus green, rainbow colormaps and interpretations that require
telling two hues apart. Blue and purple can also be hard to separate.

## Generate at print size

From the repository root use the shared settings in a local context.

```python
import matplotlib as mpl
from matplotlib.figure import Figure
from scripts.figures.common import save, style

with mpl.rc_context(style.RC):
    fig = Figure(figsize=(6.45, 3.2), layout="constrained")
    ax = fig.subplots()
    for i, (label, x, y) in enumerate(series):
        ax.plot(x, y, label=label, color=style.SERIES[i])
    ax.legend()
    save(fig, "example")
```

Use `scripts/figures/common.py` for paths and output. See `pioneer_goal.py` for an example.
Use serif text and STIX math from the theme. Aim for 8–10 pt labels
at the final TeX size, thin neutral guides, a white background and
direct annotations outside the data. Reserve room for the legend.
Use a vector PDF for lines and text. Include a PNG when a workflow
uses one. Register new generators in `make figures` and the skill index.

## Check accessibility

Run `python -m scripts.figures.proof` to create `build/figure-palette.pdf`.
It always includes grayscale. Install `colorspacious` in the active
environment to include protanopia, deuteranopia and tritanopia simulations.
Check the printed list of modes before reporting which simulations ran.
Run `python -m pytest -q tests/test_figure_style.py` to check contrast and
series encodings. The project target for small text is at least 4.5 to 1
against its background. Use dark ink on pale fills.

The palette proof checks swatches. Inspect actual figures at reading size
in the compiled PDF too. Follow intersecting curves, distinguish short
tracklets, read the smallest labels and verify that every plotted category
remains identifiable without color. Check for clipping and crossings after
layout changes. Keep captions synchronized with marker and line meanings.
