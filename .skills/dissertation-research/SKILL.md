---
name: dissertation-research
description: Find and verify PIONEER sources, trace numbers and figures to originals, resolve conflicting claims, or prepare BibTeX citations using this project's local archives.
---

# Trace a claim to evidence

Work from the repository root in `dissertation-tools`. Start with the
claim, the configuration it refers to and the quantity to verify. Check
`src/bibliography/references.bib` for existing sources and aliases.

## Find the right source

| Question | Start with |
|---|---|
| What was configured or observed in a run? | `elogs`, with date, logbook and run number |
| What was presented, and by whom? | `indico` contributions or `pioneerdoc` document versions |
| How does the implementation behave? | `github` manuals, then the tracked code and relevant commit |
| What supports a published physics claim? | Original paper or proposal, including local copies in `.context/papers/` |

```bash
python scripts/archive/context_index.py stats
python scripts/archive/context_index.py search "ATAR efficiency" --mode hybrid --limit 5 --json
python scripts/archive/context_index.py search "separating overlapping pulses" --mode semantic --source indico --json
```

Use default keyword search for identifiers and `--phrase` for adjacent words.
Use `python scripts/archive/context_index.py show ID --json` for the full passage.
IDs may change on rebuild. If the model is absent, use keywords and synonyms.
After local archive changes, `make index` updates the index offline.

The index covers four sources. Search `.context/papers/` and
`.context/presentations/` directly. GitHub search covers tracked documentation.
For code, use `git -C .context/github/REPO grep -n PATTERN` and check the
revision with `git -C .context/github/REPO rev-parse HEAD`. A default branch
can differ from software used during a run.

## Verify before citing

- Open the original file at the page, slide or entry. For an OCR hit, visually
  check decimal points, signs, subscripts, units and axes. For example,
  `pdftoppm -f 3 -l 3 -singlefile -png "$pdf" "$tmp/page"` renders PDF page 3.
- Record the source title, author, date or version, locator, and what was
  measured or assumed. Check whether apparently conflicting results use
  different cuts, denominators, detector options or analysis revisions.
- Treat slides, transcripts and the archived dissertation copy as leads
  when they summarize another source. Trace the claim to the underlying work.
- Match an existing BibTeX entry by DOI, arXiv identifier or title before
  adding one. Verify authors, title, version and publication details.
  Place `\cite{...}` where the supported claim is unambiguous.
- Keep restricted notes and local paths out of public-facing citations.
  If public support is missing, tell the author which claim needs a source.
  For a research-only request, give the evidence and caveats without editing TeX.

## Select sources for the public dissertation

Prefer the strongest source that actually supports the claim and configuration.
Use this order as an editorial preference.

1. Peer-reviewed journal articles and published proceedings.
2. Public preprints, experiment proposals and technical design reports.
3. Published theses and dissertations.
4. Formal technical documentation or a software release when the specific
   implementation is material to reproducibility.
5. A public talk only when it is the primary record of a specific contribution
   that requires attribution and no stronger source is available.
6. Internal material only in exceptional cases. Private communications are a
   last resort and require appropriate permission.

Public availability alone does not justify a citation. For original methods
described in the dissertation, explain the method directly. Keep informal
manuals, workshop summaries, plugin READMEs and inspected commit hashes in
private research notes by default. Identify the version actually used in
the methods or software appendix when known. Distinguish it from a revision
consulted while writing. Cite published prior work and explicitly credit
collaborators whose methods, data or figures are used.

Check whether an older draft now has a public preprint or journal version.
Verify access without an authenticated session before calling a talk public.
Record the speaker, title, date, meeting, URL and relevant slide numbers.
Check the rendered bibliography. The project's BibTeX style can drop URL
and eprint fields, so use a visible identifier or link in a field it prints.

Use internal presentations, meeting notes, ELOGs and qualifying-exam slides
for discovery. Keep a private record in `.context/citations/` of source keys,
locations, relevant claims and unresolved issues when replacing them.
Do not wire private files into the build. Where the author's dissertation
establishes a result, point to the methods and results instead of an annual
update. Continue to cite prior publications and credit collaborators.

If a public source describes another revision, state that revision explicitly.
Do not attach its citation to the internal value. Narrow the claim, move
provisional detail to the research notes, or flag the evidence gap for the
author. Keep attribution for borrowed figures, data and ideas visible in the
manuscript. Verify reuse clearance separately from attribution.
