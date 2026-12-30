---
name: dissertation-latex
description: Edit the dissertation's LaTeX structure, macros, math, tables, labels and references, troubleshoot compilation, or verify the rendered PDF after manuscript edits.
---

# Edit and verify LaTeX

Run commands at the repository root in `dissertation-tools`. The build changes
directory to `src/` and compiles `main.tex` with pdfLaTeX, latexmk and BibTeX.

## Place changes

- Prefer one displayed equation per line. Share a line only when the
  relations form a closely related pair that is easier to read together.
- Use `\equiv` for a quantity defined by the author, `=` for equality and
  `\simeq` for an approximation. Show the small dimensionless parameter
  above an approximation arrow when it clarifies the regime of validity.

- For a new section, insert the relevant displayed equations directly in
  the main source before Jack writes. Check signs, dimensions, normalization
  and limiting assumptions against the source or derivation. Reuse existing
  notation and labels. Give new referenceable equations unique `eq:` labels.
  Check placement alongside requested figures in the compiled manuscript.
- Follow `src/main.tex` into the relevant chapter's `main.tex`. An added
  section file needs an input in the chapter's reading order. Appendices
  enter through `src/chapters/appendices/main.tex`.
- Check `src/preamble/packages.tex`, `macros.tex` and `formatting.tex`
  before changing shared behavior. Preserve the author's review line-number
  switch. Keep local layout adjustments scoped to the affected float or table.
- Reuse `\withunit{56}{\mega\electronvolt}`, `\code{...}`, `\software{...}`
  and existing math helpers. For references use `\figref{fig:...}`,
  `\tabref{tab:...}`, `\eqnref{eq:...}`, `\secref{sec:...}` or the other
  shortcuts. They supply the object name. Put a float's label after its caption.
- The bibliography uses `unsrt` and `src/bibliography/references.bib`.
  Preserve existing keys. Generated `.bbl`, `.aux` and PDF files are build outputs.

## Verify the result

```bash
make
grep -Ei 'undefined|multiply defined|overfull|underfull|warning|^!' build/main.log
pdfinfo build/main.pdf
```

Read the final log after latexmk settles. A grep exit status of 1 means no
matches. For a failed build, fix the first causal error, then rebuild.
For citation problems also check `build/main.blg`. Compare warnings with
the existing baseline and identify any new ones.

Find the changed page using `pdftotext -layout build/main.pdf -` or SyncTeX.
Inspect the relevant PDF page and adjacent floats, especially wide tables,
equations, line numbers and cross-references. Report any unresolved issues.
