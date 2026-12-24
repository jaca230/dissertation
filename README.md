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
It installs Python 3.11, Jupyter, the analysis and figure tools, Make and Perl.
It reuses TinyTeX in `~/.TinyTeX` (macOS uses `~/Library/TinyTeX`) or downloads
it using the upstream installer. It adds missing TeX packages and puts the
build commands in the Conda environment. Rerun setup after dependency changes.
Package versions can change over time. This is a portable specification,
not a byte-for-byte snapshot.

For VS Code, launch `code .` from the activated shell so LaTeX Workshop
can find the commands. Setup creates local settings only if missing.
Run `./scripts/env/configure_vscode_settings.sh` to replace them explicitly.

## Private files

Git ignores `.context/` (reference material), `.artifacts/` (local experiments
and examples), and the archives below. The dissertation builds without these
files. On an older checkout, rename `ai_context` to `.context` and
`.playground` to `.artifacts` before running setup.

With `zip` and `unzip` installed, run `./scripts/archive_private.sh` to create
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
- `resources/` holds figures, tables and data. Run `jupyter lab` in the activated
  environment to work on the figure notebooks in `notebooks/`.
- `make examples` builds `.artifacts/build/examples.pdf`. Setup preserves
  existing examples. Run `./scripts/env/create_playground.sh --force` only
  to overwrite the example files with fresh templates.
