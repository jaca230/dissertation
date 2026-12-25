---
name: dissertation-writing
description: Draft, revise or restructure PIONEER dissertation prose, including chapter framing, section transitions, captions and appendices. Use for changes to the writing itself.
---

# Write in the dissertation's voice

Follow the relevant chapter's `main.tex` inputs and read the surrounding paragraphs.
Check what the reader already knows, which quantity this section explains and
where the detailed treatment belongs. A heading alone is a plan, not evidence
that the work has been completed.

## Style and scope

- State a concrete physical or technical claim. Replace metaphors such as
  “the bridge between hardware and analysis” with the operation performed,
  the input and the output. Cut sentences that only announce what a section omits.
- Give the reader the physical reason before introducing an implementation.
  For example, explain how a response tail moves events below an energy cut
  before introducing the corresponding correction.
- Prefer direct sentences. Remove filler before a colon. Replace “currently”
  and “still evolving” with the relevant design revision, run or date when
  time matters. Define acronyms on first use and keep notation consistent.
- Use “including”, “such as” or “examples include” for partial lists.
  Reserve exhaustive language for an inventory known to be complete.
- Preserve the author's degree of certainty and attribution. Separate the
  collaboration's design goals, simulations, prototype measurements and
  the author's own contributions. State a limitation where it changes the
  interpretation. Flag missing evidence rather than filling in a plausible result.
- Keep overviews readable. Move detailed implementation or algebra to the
  appropriate technical section or appendix, with a specific cross-reference.

## Choose the relevant section guide

Read only the guide that applies. Paths are relative to this skill.

| Topic | Guidance |
|---|---|
| Lepton flavor universality and pion decay | [Physics motivation](references/physics_motivation.md) |
| Event counting, cuts and corrections | [Measurement strategy](references/measurement_strategy.md) |
| Calorimetry, tracker and active target | [Detector overview](references/detector_overview.md) |
| Monte Carlo, detector response and reconstruction | [Simulation](references/simulation.md) |
| Trigger streams, throughput and compression | [DAQ](references/daq.md) |
| Derivations and implementation details | [Appendices](references/appendices.md) |

Treat values in style guides as orientation. Verify the source and precision
before using a number in the manuscript. Preserve existing labels, citation
keys and notation when editing. For changes to TeX, check the rendered passage
using the project build guidance.

## Integrate evidence

Apply the [source selection guidance](../dissertation-research/SKILL.md)
when drafting claims. Use internal slides as research leads. For the author's
own analysis, explain the method, show the result and cross-reference it.
Do not cite qualifying exams or annual updates as substitutes for that work.
Keep collaborator contributions explicit. When a claim relies on a particular
design study, identify its revision and keep its assumptions with the number.
