---
name: dissertation-review
description: Review a dissertation section, chapter or PDF for technical consistency, unsupported claims, notation, prose and figure problems. Use for critiques and pre-submission checks.
---

# Review like a technical reader

Match the requested scope. For a review request, give findings first.
Make edits when requested. For a diff review, distinguish new issues
from pre-existing limitations.

## Follow the argument

Read the surrounding section and follow the relevant sources, equations and
plots. Identify what the reader is meant to conclude. Check the parts that
could change that conclusion.

- **Physics and reconstruction.** Check definitions, charge states, decay
  channels, units, cuts and sample denominators. Distinguish a truth-level
  quantity from its reconstructed counterpart. A gain in a classifier metric
  needs supporting analysis before it implies a gain in physics sensitivity.
- **Rates and uncertainties.** Recompute a representative row or stated
  ratio from the given assumptions. Check prescales, overlapping streams,
  bytes versus bits, statistical and systematic contributions, and rounding.
- **Evidence.** Compare a cited value with the original source at the
  stated configuration. Mark unresolved discrepancies explicitly.
  Avoid inferring a completed measurement from a proposed target.
- **Reader experience.** Check acronym first use, repeated explanations,
  ambiguous pronouns, figure callouts, captions and appendix references.
  Inspect the actual PDF for layout findings. Note empty headings as
  drafting gaps when relevant to the requested scope.

## Report actionable findings

Lead with issues that affect physics conclusions or reproducibility.
Give the source file and line, label, or PDF page, then the consequence
and smallest useful correction. Separate verified errors from questions
for the author and optional stylistic suggestions. If no substantive issues
surface, say which checks were performed and what remains unverified.

## Audit presentation citations

Check both the compiled bibliography and captions against the
[source selection guidance](../dissertation-research/SKILL.md). Distinguish
public talks, restricted decks and the author's own progress reports.
Check every use of a repeated key. Verify the replacement supports the same
quantity, design and date. Flag inaccessible sole sources and missing
credits, including figures whose original source differs from the citation
supporting the surrounding text. Report outstanding reuse questions.
