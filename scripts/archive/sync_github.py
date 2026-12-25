#!/usr/bin/env python3
"""Clone and fast-forward the GitHub repositories owned by jaca230."""

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import requests
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / ".context" / "github"
OWNER = "jaca230"


def repositories():
    token = (
        os.getenv("GH_TOKEN")
        or os.getenv("GITHUB_TOKEN")
        or dotenv_values(ROOT / ".env", interpolate=False).get("GITHUB_TOKEN")
    )
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    endpoint = "user/repos" if token else f"users/{OWNER}/repos"
    names = set()
    for page in range(1, 10001):
        params = {"per_page": 100, "page": page}
        if token:
            params["affiliation"] = "owner"
        response = requests.get(
            f"https://api.github.com/{endpoint}",
            params=params,
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        for repo in response.json():
            name = repo["name"]
            if (
                repo["owner"]["login"].lower() != OWNER
                or not re.fullmatch(r"[a-zA-Z0-9_.-]+", name)
                or name in {".", "..", ".snapshots", ".git"}
            ):
                raise ValueError(
                    "Unexpected owner or repository name in GitHub response"
                )
            names.add(name)
        if "next" not in response.links:
            break
    if not names:
        raise ValueError(f"No repositories found for {OWNER}")
    return sorted(names, key=str.casefold)


def git(path, *args):
    return subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false", *args],
        cwd=path,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        env={
            **os.environ,
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_SSH_COMMAND": "ssh -o BatchMode=yes -o ConnectTimeout=15",
            "GIT_LFS_SKIP_SMUDGE": "1",
        },
    ).stdout.strip()


def sync_repo(path, remote):
    if path.is_symlink():
        return "skipped symlink"
    if not path.exists():
        git(path.parent, "clone", "--quiet", "--", remote, path.name)
        return "cloned"
    if (
        not (path / ".git").is_dir()
        or git(path, "remote", "get-url", "origin") != remote
    ):
        return "skipped unrelated directory or origin"
    if git(path, "status", "--porcelain"):
        return "skipped local changes"
    branch = git(path, "branch", "--show-current")
    if (
        not branch
        or git(
            path, "for-each-ref", "--format=%(upstream:short)", f"refs/heads/{branch}"
        )
        != f"origin/{branch}"
    ):
        return "skipped detached or untracked branch"
    git(path, "fetch", "--quiet", "origin")
    before = git(path, "rev-parse", "HEAD")
    target = git(path, "rev-parse", f"refs/remotes/origin/{branch}")
    if before == target:
        return "current"
    git(path, "merge", "--ff-only", "--no-overwrite-ignore", target)
    return (
        "updated"
        if git(path, "rev-parse", "HEAD") == target
        else "skipped local commits"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--list", action="store_true", help="list repositories without cloning"
    )
    args = parser.parse_args()
    os.umask(0o077)
    names = repositories()
    if args.list:
        print(*names, sep="\n")
        return 0
    DEST.mkdir(parents=True, exist_ok=True)
    failed = []
    for number, name in enumerate(names, 1):
        if number > 1:
            time.sleep(1)
        print(f"{number}/{len(names)} {name}", end=" ", flush=True)
        try:
            status = sync_repo(DEST / name, f"git@github.com:{OWNER}/{name}.git")
        except (subprocess.CalledProcessError, OSError) as exc:
            status = f"failed ({exc})"
        print(status, flush=True)
        if status.startswith(("skipped", "failed")):
            failed.append(name)
    if failed:
        print("Not synchronized: " + ", ".join(failed), file=sys.stderr)
    return int(bool(failed))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, requests.RequestException, OSError) as error:
        sys.exit(str(error))
