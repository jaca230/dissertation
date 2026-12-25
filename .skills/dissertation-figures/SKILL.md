---
name: dissertation-figures
description: Style dissertation figures for consistent color, typography and colorblind accessibility, regenerate plots and diagrams, trace a LaTeX figure to its Python generator, or diagnose mismatches between generated assets and the compiled PDF.
---

# Regenerate the figure the reader sees

For new artwork or style revisions, read [figure style and accessibility](references/figure-style.md). Use the shared theme in `scripts/figures/style.py`.
Run `make figures` to regenerate the complete set or run a single script,
for example `python scripts/figures/history.py`. Run `make` to compile the
manuscript after checking the generated assets.

Trace each label to its `\includegraphics` path relative to `src/`. Check
`build/main.fls` to confirm that LaTeX loaded the expected file.

| Figure family | Generator in `scripts/figures/` | Output under `resources/figures/generated/` |
|---|---|---|
| Historical apparatus and PIONEER layout | `history.py` | `history/` |
| ATAR decays and reconstruction | `atar.py` | `atar/` |
| Phase-I goal comparison | `pioneer_goal.py` | `pioneer_goal_comparison.*` |
| Energy, timing, tail and topology | `measurement_strategy.py` | `measurement_strategy/` |
| DAQ layers | `daq_architecture.py` | `daq_architecture/` |
| Trigger menu and streams | `daq_triggers.py` | `daq_triggers/` |

1. Check data, units, normalization, uncertainties and source attribution.
   The historical panels use independent scales. Keep source locators in
   their captions. The ATAR reconstruction uses illustrative pulses and
   hit positions. Use total positron energy throughout the decay plots.
2. Edit the Python generator. Use `common.save` for consistent output
   paths and vector PDF metadata. Keep imports free of file writes.
3. Check regenerated siblings with `git status --short`. If the manuscript
   uses a separate copy, update the consumed asset or point TeX at the intended
   generated file. Preserve unrelated figures and source attribution.
4. Build with `make`. Inspect the rendered page at reading size. Check units,
   labels, legend, contrast, clipping and panel order. Confirm the caption
   describes the plotted quantity and the text explains why the figure matters.

For a borrowed graphic, compare the image with the original source. Credit
the creator and identify the exact figure or slide in the caption. Follow the
[source selection guidance](../dissertation-research/SKILL.md) for evidence
and document any outstanding permission question privately. A public paper
describing similar hardware may show a different design.
