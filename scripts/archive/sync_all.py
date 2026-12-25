#!/usr/bin/env python3
"""Sync PSI, UW and GitHub archives with two workers, then update the private search index."""

import argparse
import asyncio
import fcntl
import os
import sys
from pathlib import Path

if __package__:
    from .download_limits import parse_args
else:
    from download_limits import parse_args

ROOT = Path(__file__).resolve().parents[2]


async def run(name, flags):
    if name == "index":
        command = [Path(__file__).with_name("context_index.py").resolve(), "build"]
    else:
        command = [Path(__file__).with_name(f"sync_{name}.py").resolve(), *flags]
    print(f"[{name}] Starting", flush=True)
    process = await asyncio.create_subprocess_exec(
        sys.executable,
        "-u",
        *command,
        cwd=ROOT,
        env={**os.environ, "PIONEER_COMBINED_SYNC": "1"},
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    try:
        async for line in process.stdout:
            print(f"[{name}] {line.decode(errors='replace').rstrip()}", flush=True)
        code = await process.wait()
    finally:
        if process.returncode is None:
            try:
                process.terminate()
            except ProcessLookupError:
                pass
            await process.wait()
    print(
        f"[{name}] {'Complete' if code == 0 else f'Failed (exit {code})'}", flush=True
    )
    return code


async def sync_all(flags):
    async def uw():
        # Keep the two UW hosts sequential even when one fails.
        elog = await run("elogs", flags)
        await asyncio.sleep(1)
        doc = await run("pioneerdoc", flags)
        return elog, doc

    async def other():
        indico = await run("indico", flags)
        github = await run("github", [])
        return indico, github

    (elog, doc), (indico, github) = await asyncio.gather(uw(), other())
    index = await run("index", [])
    results = {
        "elogs": elog,
        "pioneerdoc": doc,
        "indico": indico,
        "github": github,
        "index": index,
    }
    failed = [name for name, code in results.items() if code]
    if failed:
        print("Incomplete steps: " + ", ".join(failed), file=sys.stderr)
    return int(bool(failed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh", action="store_true", help="redownload eligible attachments"
    )
    args = parse_args(parser)
    flags = ["--max-file-mb", str(args.max_file_mb)]
    if args.include_mp4:
        flags.append("--include-mp4")
    if args.refresh:
        flags.append("--refresh")
    os.umask(0o077)
    context = ROOT / ".context"
    context.mkdir(exist_ok=True)
    with (context / ".sync.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit("Another combined sync is already running.")
        return asyncio.run(sync_all(flags))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
