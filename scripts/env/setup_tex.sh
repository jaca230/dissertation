#!/usr/bin/env bash
# Called with the project's Conda environment first on PATH.
set -euo pipefail
env_bin="${1:?Run setup_conda_env.sh}"
[[ -d "$env_bin/../conda-meta" ]] || exit 1
case "$(uname)" in
  Darwin) parent="$HOME/Library"; tex_root="$parent/TinyTeX" ;;
  Linux) parent="$HOME"; tex_root="$parent/.TinyTeX" ;;
  *) echo "Use Linux, WSL or macOS." >&2; exit 1 ;;
esac

# The upstream installer replaces an existing tree. Only run it for a new one.
if [[ ! -e "$tex_root" && ! -L "$tex_root" ]]; then
  work="$(mktemp -d)"
  trap 'rm -rf "$work"' EXIT
  curl -fsSL https://yihui.org/tinytex/install-bin-unix.sh -o "$work/install.sh"
  TMPDIR="$work" TINYTEX_DIR="$parent" sh "$work/install.sh" "" --no-path
fi

managers=("$tex_root"/bin/*/tlmgr)
if [[ ${#managers[@]} != 1 || ! -x "${managers[0]}" ]]; then
  echo "Expected one TinyTeX installation under $tex_root/bin. Check that directory." >&2
  exit 1
fi
tex_bin="$(dirname "${managers[0]}")"
export PATH="$tex_bin:$PATH"
packages=(
  latexmk synctex texcount bibtex pdftex latex amsmath amsfonts booktabs
  geometry graphics hyperref lineno siunitx pgf tikz-feynman mathtools
  microtype caption float placeins enumitem xcolor cleveref csquotes
  threeparttable multirow makecell grfext pdflscape
)
installed="$(tlmgr info --only-installed --data name)"
missing=()
for package in "${packages[@]}"; do
  if ! grep -Fxq "$package" <<< "$installed"; then
    missing+=("$package")
  fi
done
if (( ${#missing[@]} )); then
  tlmgr install "${missing[@]}"
fi

# latexmk launches other TeX programs, so its children need the same PATH.
for tool in latexmk pdflatex bibtex texcount synctex; do
  [[ -x "$tex_bin/$tool" ]] || { echo "Missing $tex_bin/$tool" >&2; exit 1; }
  {
    echo '#!/usr/bin/env bash'
    printf 'export PATH=%q:"$PATH"\n' "$tex_bin"
    printf 'exec %q "$@"\n' "$tex_bin/$tool"
  } > "$env_bin/$tool"
  chmod +x "$env_bin/$tool"
done
