#!/usr/bin/env python3
"""Install missing workspace recommendations in the current VS Code environment."""

import argparse
import json
import shutil
import subprocess
from pathlib import Path

RECOMMENDATIONS = Path(__file__).resolve().parents[2] / ".vscode" / "extensions.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="report missing extensions without installing",
    )
    args = parser.parse_args()
    code = shutil.which("code")
    if not code:
        parser.error("Run from the VS Code integrated terminal with 'code' on PATH.")
    extensions = json.loads(RECOMMENDATIONS.read_text(encoding="utf-8"))[
        "recommendations"
    ]
    result = subprocess.run(
        [code, "--list-extensions"], check=False, text=True, stdout=subprocess.PIPE
    )
    if result.returncode:
        return result.returncode
    installed = set(result.stdout.lower().splitlines())
    missing = []
    for extension in extensions:
        if extension.lower() in installed:
            print(f"Installed  {extension}")
        else:
            print(f"Missing    {extension}")
            missing.append(extension)
    if args.check:
        return int(bool(missing))
    failed = []
    for extension in missing:
        print(f"Installing {extension}", flush=True)
        if subprocess.run(
            [code, "--install-extension", extension], check=False
        ).returncode:
            failed.append(extension)
    if failed:
        print("Failed to install " + ", ".join(failed))
        return 1
    print("All recommended extensions are installed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
