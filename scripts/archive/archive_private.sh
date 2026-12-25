#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
for dir in .context .artifacts; do
  [[ -d "$dir" ]] || { echo "Missing $dir" >&2; exit 1; }
done
archive="dissertation-private-$(date +%Y%m%d-%H%M%S).zip"
[[ ! -e "$archive" ]] || { echo "$archive already exists" >&2; exit 1; }
umask 077
zip -qryT "$archive" .context .artifacts
du -h "$archive"
