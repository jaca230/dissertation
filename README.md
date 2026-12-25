# Dissertation workspace

## First build on a new computer

Use Bash on Linux, WSL (Ubuntu on Windows), or macOS with Git, Conda,
`tar`, and internet access. Run from the repository root. If you have a
private ZIP, extract it here **before setup** to restore your local files.

```bash
./scripts/env/setup_conda_env.sh
conda activate dissertation-tools
make
```

The PDF is `build/main.pdf`. For an agent or a shell without Conda activation,
use `conda run --no-capture-output -n dissertation-tools make` after setup.

The script creates or updates the named environment from `environment.yml`.
It installs Python 3.11, the analysis and figure tools, Make and Perl.
It reuses TinyTeX in `~/.TinyTeX` (macOS uses `~/Library/TinyTeX`) or downloads
it using the upstream installer. It adds missing TeX packages and puts the
build commands in the Conda environment. Rerun setup after dependency changes.
Package versions can change over time. This is a portable specification,
not a byte-for-byte snapshot.

## Working with agents

[AGENTS.md](AGENTS.md) maps common tasks to the project skills in
[`.skills/`](.skills/). Agents can select skills by task, or you can name one
explicitly. For example, “Use `$dissertation-review` to check the rate
assumptions in Chapter 2 before editing.” The writing skill links to separate
section guides so you can refine one topic without changing the general style.

The relative link `.agents/skills` points to the same directory for Codex.
If your checkout does not preserve symlinks, the links in `AGENTS.md`
still point directly to the skill files.

## VS Code extensions

For VS Code, launch `code .` from the activated shell so LaTeX Workshop
can find the commands. Setup creates local settings only if missing.
Run `./scripts/env/configure_vscode_settings.sh` to replace them explicitly.

In the VS Code integrated terminal, run `make vscode` to install missing
extensions from `.vscode/extensions.json`. On WSL, use a window connected to
your Linux distribution. Run `python scripts/env/install_vscode_extensions.py --check`
to list current status without installing anything. It returns 1 if any
recommendations are missing. Regular builds and Conda setup leave extensions alone.

- LaTeX Workshop handles builds, citations, PDF preview and SyncTeX. Open
  `src/main.tex` first so the extension can find the dissertation root.
- Code Spell Checker checks prose as you type.
- Python and Ruff support the project scripts.
  Select `dissertation-tools` for the Python interpreter.

## Private files

Git ignores `.context/` (reference material), `.artifacts/` (local experiments
and examples), and the archives below. The dissertation builds without these
files. On an older checkout, rename `ai_context` to `.context` and
`.playground` to `.artifacts` before running setup.

With `zip` and `unzip` installed, run `./scripts/archive/archive_private.sh` to create
and test a timestamped ZIP in the repository root. It includes both directories
and is unencrypted. Transfer it privately. On the new computer, run
`unzip /path/to/dissertation-private-YYYYMMDD-HHMMSS.zip` in the clone.

For email attachment limits, split the ZIP into 15 MiB pieces and send each
separately. Replace the example filename with the one printed by the script.

```bash
archive=dissertation-private-YYYYMMDD-HHMMSS.zip
split -b 15m "$archive" "$archive.part-"
# In the new clone with all parts present, set archive to the same name.
cat "$archive".part-* > "$archive"
unzip -t "$archive" && unzip "$archive"
```

## Working files

- `src/main.tex` includes chapters, the preamble and `src/bibliography/references.bib`.
- `resources/` holds figures, tables and data. The scripts are grouped by task.
- `scripts/figures/` contains the plot generators and shared styling.
- `scripts/archive/` contains sync, search, indexing and private ZIP tools.
- `scripts/env/` contains the Conda, TeX, VS Code and playground setup tools.
- `make examples` builds `.artifacts/build/examples.pdf`. Setup preserves
  existing examples. Run `./scripts/env/create_playground.sh --force` only
  to overwrite the example files with fresh templates.

## Dissertation figures

Run `make figures` in the active Conda environment to regenerate the Python
artwork, then `make` to build the PDF. To rebuild a single family, run
its Python script directly, for example `python scripts/figures/atar.py`.
The [figure index](.skills/dissertation-figures/SKILL.md) lists the generators
and their output paths in `resources/figures/generated/`.
See the [figure style guide](.skills/dissertation-figures/references/figure-style.md)
and [shared palette](scripts/figures/style.py). Run `python -m scripts.figures.proof`
to preview the palette under grayscale and, with the optional `colorspacious`
package installed, three color vision simulations.

## Sync all sources and update the search index

Run `make sync` from the repository root in `dissertation-tools`. It uses
the existing root `.env` credentials described below. The equivalent command
is `python scripts/archive/sync_all.py`. Normal `make` still builds the dissertation.

There are two workers. One runs ELOG followed by PIONEER Doc, and
the other runs Indico followed by GitHub. Each document service gets
at most one active request with at least one second between request
starts. HTTP 429 stops that source without a retry. A lock prevents
overlapping combined runs. Avoid starting separate downloaders alongside it.

The combined command prefixes output by source. It keeps the MP4 exclusion
and 256 MB cap. The Python command accepts `--max-file-mb`, `--include-mp4`
and `--refresh` for the three document services. After all four finish,
the incremental indexer runs even if a source failed. Failed steps are listed and the
command exits nonzero. To update only the index offline, run `make index`.

## GitHub repositories

`make github` syncs the repositories owned by `jaca230` and rebuilds the
index. `make sync` includes the same GitHub step. Run
`python scripts/archive/sync_github.py --list` to preview repository names.

The script discovers public repositories through the GitHub API. To
include future private repositories, set `GITHUB_TOKEN` in the root `.env`
with read access to repository metadata. The shell variables `GH_TOKEN`
and `GITHUB_TOKEN` take precedence. Cloning and fetching use your existing
GitHub SSH credentials and require read access to the repositories.

The script clones one repository at a time into `.context/github/<name>/`
and waits one second between repositories. These are ordinary Git clones
without recursive submodule checkout or LFS object downloads. Attachment
filters do not apply to Git history. Clean tracking branches update by
fast-forward only. The script reports skipped or failed checkouts, keeps
local edits and never removes repositories. The separate dissertation
clone reflects GitHub, independent of local dissertation edits.

The four original manual and notes exports are preserved under
`.context/github/.snapshots/`. The private ZIP includes these snapshots
and all clones, including Git history and local files. Keep it private.

## Search the local archives

Activate `dissertation-tools` in the repository root. Run `make semantic`
once on a new machine to fetch and verify the pinned MiniLM model and
build the index. This downloads about 23 MB of public model assets from
[Hugging Face](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2).
The model runs locally on CPU. Documents and queries stay on the machine.
After setup, `make index` and the indexing step of `make sync` automatically
update both indexes offline. Without the model, keyword search still works.

```bash
python scripts/archive/context_index.py stats
python scripts/archive/context_index.py search "trigger latency" --source indico
python scripts/archive/context_index.py search "how to distinguish overlapping signals" --mode semantic
python scripts/archive/context_index.py search "ATAR efficiency" --mode hybrid --limit 5 --json
```

- Keyword search is the default and requires every term. Use `--phrase`
  to require adjacent words in order. This works well for run IDs.
- Semantic search ranks passages by cosine similarity. Long passages
  are split into overlapping chunks. Each result links to the original
  passage, with a snippet from its best matching chunk.
- Hybrid search combines keyword and semantic rankings. Use it for
  technical terms and broader concepts together. Similarity measures
  relevance and does not verify a claim.

Use `--source elogs`, `--source indico`, `--source pioneerdoc` or `--source github` to narrow
any search. For a full passage, replace ID in
`python scripts/archive/context_index.py show ID` with the number shown in brackets. Both commands accept `--json`
for JSON Lines. Cite the original file and location since IDs can change.

The index covers ELOG text, PIONEER Doc records, Indico contributions,
sessions and custom pages, plus PDF, PPTX, ODP, DOCX, TXT, MD, HTML and
VTT text in the three document archives. GitHub search covers tracked
documentation in those text and document formats plus TeX and RST, up
to 32 MB per file. It skips generated MkDocs sites, duplicate Doxygen LaTeX output,
raw calibration text tables under `resources/calib/`, preserved snapshots
and untracked files. Use `git -C .context/github/<name> grep -n PATTERN` for
implementation code. PDF page numbers start at 1. Poppler
extracts embedded PDF text. For pages with fewer than 20 letters or digits,
Tesseract attempts English OCR. Results containing OCR are labeled.
Review equations, plots, numbers and units in the original PDF. Figures on
text-heavy pages, images in slide decks, spreadsheets and audio/video
content need separate review. Original files are unchanged.

`make index` checks modification times and sizes and removes deleted files
from search. The first OCR and embedding pass can take several minutes.
Completed embedding batches survive interruptions. Rerun `make index`
to finish. Use `python scripts/archive/context_index.py build --force` for a full
rebuild. The SQLite FTS5 database in `.context/.index/` contains private
text and vectors. The private ZIP includes this directory.

## Attachment limits for all three sync scripts

ELOG, Indico and PIONEER Doc skip MP4 recordings and files larger than
256 MB (256,000,000 bytes) by default, including during `--refresh`.
Existing files stay in place. Metadata retains references to excluded files.
When the server omits the size, the script stops at the first chunk over
the cap and discards the temporary file. A later sync may retry that transfer.

Use `--max-file-mb 512` to raise the limit or `--max-file-mb 0` to remove it.
Use `--include-mp4` to allow MP4s within the selected limit. For example,
to download a particular document including any large recordings, run
`python scripts/archive/sync_pioneerdoc.py --doc 625 --include-mp4 --max-file-mb 0`.

## PIONEER ELOG archive

With `dissertation-tools` activated, edit the repository-root `.env` locally.
On a fresh clone, create it with `(umask 077; cp -n .env.example .env)`.
Fill in `ELOG_USERNAME` and `ELOG_PASSWORD` inside the single quotes.
Escape a literal single quote as `\'` and a backslash as `\\`. Environment
variables with the same names take precedence. Keep the template blank.

```bash
python scripts/archive/sync_elogs.py --list
python scripts/archive/sync_elogs.py --book DAQ
python scripts/archive/sync_elogs.py
```

The first command lists the public index. The second syncs one logbook.
The third syncs all listed logbooks using your account. Use only for
material you have permission to archive. Requests run sequentially with
a half-second minimum interval. A full sync can take a while and attachments
can be large. A rejected login stops the run to avoid repeated login attempts.

Each `.context/elogs/<book>/<id>/entry.json` contains the source URL, header,
fields, text, message HTML and attachment URLs. Files go in the adjacent
`attachments/` folder. Rerun to resume, fetch new IDs or repair missing
attachments. Add `--refresh` to fetch edits and replace saved attachments.
Remote deletions do not remove local copies. Check any reported count
mismatches or failed books before treating the archive as complete.

Both `.env` and `.context/` are ignored by Git. The private ZIP script
**includes the downloaded logs and attachments** because it archives
`.context/`. It excludes the root `.env`. The ZIP is unencrypted.

Interactive terminals show progress bars for logbooks, entries and attachment
transfers. Files without a known size show bytes and speed. Download totals
count decoded response bodies, including HTML and attachments, so they can
differ from network traffic and disk usage. Status goes to stderr.

Each run uses a single in-memory session. The script submits credentials
only when a logbook summary presents the login form, at most once per
nonempty logbook. The final summary counts requests and login attempts
separately. No session cookies are saved between runs.

## PSI Indico archive

Run from the repository root in `dissertation-tools`. The downloader covers
15146, 16005, 16647, 17617, 17600 and 18715, all over HTTPS.

Public events work with a blank `INDICO_TOKEN`. For restricted content,
sign in at [PSI Indico](https://indico.psi.ch/user/tokens/) and create a
personal API token with both [read scopes](https://docs.getindico.io/en/stable/http-api/access/),
`read:legacy_api` for exports and `read:everything` for pages and files.
If PSI limits token creation, contact the site administrator. Your account
must already have event access. Enter the token in the root `.env` as
`INDICO_TOKEN='...'`. Leave `.env.example` blank. The script sends the
token only to PSI Indico and does not use your ELOG password.

```bash
python scripts/archive/sync_indico.py --list
python scripts/archive/sync_indico.py --event 17617
python scripts/archive/sync_indico.py --metadata-only
python scripts/archive/sync_indico.py
```

The full public archive includes several GB of files. Repeat `--event` to
select multiple meetings. Each run refreshes metadata unless using `--list`.
Under `.context/indico/<event>/`, `event.json` contains contributions,
abstracts and speakers, `sessions.json` holds the timetable export,
`pages.json` contains overview and custom page text and links, and
`files.json` maps attachment IDs to downloads in `files/`. External resources
are kept as links. File counts reflect the accessible exports only.

Rerun to resume at file boundaries. The script checks sizes and checksums
when available. Use `--refresh` to download existing files again. An
incomplete event gives a nonzero exit status after the other events run.
The unencrypted private ZIP includes this archive. Keep it private and
respect each meeting's circulation restrictions.

## PIONEER Document Database

Set `PIONEERDOC_EMAIL` and `PIONEERDOC_PASSWORD` in the private root `.env`
using your [PIONEER Doc](https://pioneer.npl.washington.edu/pioneerdoc/dashboard)
account. In the activated environment, run one of the following commands.

```bash
python scripts/archive/sync_pioneerdoc.py --list
python scripts/archive/sync_pioneerdoc.py --doc 624
python scripts/archive/sync_pioneerdoc.py --metadata-only
python scripts/archive/sync_pioneerdoc.py
```

The last command reads the complete visible catalog and downloads files
linked on each document page. It signs in once per run, spaces requests
by at least half a second and displays progress in the terminal. External
links are recorded only. The script does not request revision history.
Use `--list` to refresh the catalog before selecting new IDs with `--doc`.

The local archive contains `.context/pioneerdoc/index.json` and numbered
folders with `document.json` and attachments. Rerun to resume. Files matching
the locally recorded size are skipped. Use `--refresh` for replacements.
The private ZIP includes restricted material from this folder. Keep it
within the authorized audience.
