#!/usr/bin/env bash

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
env_file="${repo_root}/environment.yml"

if ! command -v conda >/dev/null 2>&1; then
  echo "conda is required but was not found on PATH." >&2
  exit 1
fi

env_name="$(awk '/^name:/{print $2; exit}' "${env_file}")"

if conda env list | awk -v name="$env_name" '$1 == name {found=1} END {exit !found}'; then
  conda env update -n "$env_name" -f "$env_file"
else
  conda env create -f "$env_file"
fi

env_prefix="$(conda run -n "$env_name" python -c 'import sys; print(sys.prefix)')"
env_bin="$env_prefix/bin"
export PATH="$env_bin:$PATH"

"$repo_root/scripts/env/setup_tex.sh" "$env_bin"
cat > "${env_bin}/lw-open-pdf-external" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "usage: lw-open-pdf-external <pdf-path>" >&2
  exit 2
fi

pdf_path="$1"

if [[ ! -e "${pdf_path}" ]]; then
  echo "PDF not found: ${pdf_path}" >&2
  exit 1
fi

if command -v wslview >/dev/null; then
  exec wslview "$pdf_path"
elif command -v wslpath >/dev/null && command -v powershell.exe >/dev/null; then
  exec powershell.exe -NoProfile -NonInteractive -Command "Start-Process -FilePath '$(wslpath -w "$pdf_path" | sed "s/'/''/g")'"
elif [[ "$(uname)" == Darwin ]]; then
  exec open "$pdf_path"
else
  exec xdg-open "$pdf_path"
fi
EOF

chmod +x "${env_bin}/lw-open-pdf-external"

"${repo_root}/scripts/env/create_playground.sh"
if [[ ! -e "$repo_root/.vscode/settings.json" ]]; then
  "$repo_root/scripts/env/configure_vscode_settings.sh"
fi

echo "Conda env ready at: ${env_prefix}"
echo "Activate with: conda activate ${env_name}"
