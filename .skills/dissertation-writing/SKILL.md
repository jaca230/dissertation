---
name: dissertation-writing
description: Prepare new sections with figures and equations in the manuscript and factual bullets in the reading copy. Use for section planning, research notes, numbers, sources and appendix drafting on request.
---

# Prepare the information Jack needs to write

Jack composes the main chapters. Put the research in the matching chapter
in `src/reading/`, compiled by `src/reading.tex`. Never insert notes into
`src/chapters/` or replace manuscript prose during a reading-copy task.
Preserve existing prose even if some passages are AI-assisted. Draft appendix
prose only when requested.

## Prepare a new section

When Jack starts a section, prepare both copies before he writes. A request
for reading notes alone stays in the reading copy.

1. Inspect the section, nearby material and existing labels. Research the
   content as described below. Reuse figures and equations already in place.
2. Follow the [figure skill](../dissertation-figures/SKILL.md) to create or
   locate requested figures and insert them into the main section. Include
   short descriptive captions, attribution and stable labels.
3. Follow the [LaTeX skill](../dissertation-latex/SKILL.md) to typeset the
   equations needed for the argument. Verify conventions and label each
   equation Jack will reference. Place figures and equations in discussion
   order with space in the TeX source for Jack's paragraphs. Leave the
   surrounding narrative to Jack.
4. Match that order in the reading copy. Identify each figure or equation
   by its TeX label, explain what it establishes, define symbols and units,
   and link the relevant data or derivation. Include assumptions and limits.
5. Build and inspect both PDFs. Report the inserted labels and any specific
   missing data or permissions. Never invent results or use a placeholder
   as a substitute for a requested plot.

## Research the section before writing bullets

1. Follow `src/main.tex` to the section and read its current text, figures,
   equations, tables and relevant appendix. Match the heading and order in
   the reading copy. Cover the substance of the whole requested passage.
   A heading-only section calls for research too.
2. Use the [research skill](../dissertation-research/SKILL.md). Do the
   information gathering yourself. Open the original sources and extract
   the specific findings, definitions, numbers, apparatus, methods, cuts,
   uncertainties and limitations. Check the revision and date. Trace internal
   leads to the paper, actual run record or code. Keep private material
   out of tracked files. Give private locators separately if needed.
3. Organize declarative bullets in the order Jack could use for paragraphs.
   Give the key result, the physical reason, how it was obtained and why it
   matters to this measurement. Explain symbols and supply units, sample,
   detector configuration, denominator and uncertainty type where applicable.
   Include the meaningful comparison and show arithmetic for derived values.
   Distinguish requirements, simulations, measurements and illustrations.
4. Keep clickable source links immediately under the bullets they support.
   Use a direct page link plus a visible table, figure, equation or section
   locator where available. Use software revisions for implementation notes.
   Credit collaborators. Links in the reading copy are research aids.
   The second pass handles formal citations.
5. Resolve differences in assumptions and sources when possible. If a value
   remains unknown, say precisely what is established and which evidence is
   missing. Never supply a plausible number to fill a gap. Do not leave
   questions, scavenger hunts, instructions to look things up, lists of
   topics alone or polished paragraphs for Jack to paraphrase.
6. Run `make reading`, check the log, inspect the rendered page and verify
   the links in the PDF. For notes-only work, verify the manuscript is unchanged.
   Iterate on the requested reading section as new evidence arrives.

For example, a useful tail-correction bullet is

```tex
\begin{itemize}
  \item PIENU applied a factor of \(1.0316\pm0.0012\) for signal below
    the cut. Its fractional uncertainty was \(0.0012/1.0316\simeq
    1.16\times10^{-3}\), about twelve times the Phase I relative goal.
\end{itemize}
\sources{\pienu, \proposal{6}{Phase I precision goal}.}
```

When Jack has written a passage and requests editing, use the
[second pass](../dissertation-second-pass/SKILL.md). Keep reading notes
available for later iterations. The style guidance below applies to appendix
drafting and feedback within the limits of the second pass.

Follow the relevant chapter's `main.tex` inputs and read the surrounding paragraphs.
Check what the reader already knows, which quantity this section explains and
where the detailed treatment belongs. A heading alone is a plan, not evidence
that the work has been completed.

For appendix drafts and revisions, follow the [concise derivation
guide](references/appendices.md). Keep the physical reasoning and the
calculation that establishes each result. Cut repeated explanations first.

## Style and scope

- Write for a reader who has only the manuscript. In prose, figures and
  captions, avoid references that depend on chat history or undocumented
  production steps. Keep run-specific details such as local event numbers
  in reproduction notes unless the manuscript defines them and explains
  why they matter.

- Prefer one displayed equation per line. Share a line only when the
  relations form a closely related pair that is easier to read together.
- Use `\equiv` for a quantity defined by the author, `=` for equality and
  `\simeq` for an approximation. Show the small dimensionless parameter
  above an approximation arrow when it clarifies the regime of validity.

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
