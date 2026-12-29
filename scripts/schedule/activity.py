"""Read-only daily Git evidence for the writing dashboard."""

import re
import subprocess
from collections import defaultdict
from datetime import date, timedelta
from difflib import SequenceMatcher
from pathlib import Path

SOURCES = ("src/chapters", "src/reading")
FIGURES = "resources/figures/generated"


def git(root, *args, data=None):
    return subprocess.run(
        ["git", "-C", root, *args],
        input=data,
        capture_output=True,
        check=True,
        timeout=10,
    ).stdout.decode("utf-8", errors="replace")


def sources(root, rev):
    """Read a revision's TeX files without checking it out."""
    files = {}
    if rev is None:
        paths = git(
            root,
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "--",
            *SOURCES,
        )
        for name in paths.splitlines():
            path = root / name
            if (
                name.endswith(".tex")
                and path.is_file()
                and path.resolve().is_relative_to(root.resolve())
                and not path.is_symlink()
            ):
                files[name] = path.read_text().splitlines()
        return files
    paths = [
        p
        for p in git(
            root, "ls-tree", "-r", "--name-only", rev, "--", *SOURCES
        ).splitlines()
        if p.endswith(".tex")
    ]
    if paths:
        requests = "".join(f"{rev}:{p}\n" for p in paths).encode()
        # Request all blobs together. Git reports byte lengths, including UTF-8.
        raw = subprocess.run(
            ["git", "-C", root, "cat-file", "--batch"],
            input=requests,
            capture_output=True,
            check=True,
            timeout=10,
        ).stdout
        pos = 0
        for path in paths:
            end = raw.index(b"\n", pos)
            size = int(raw[pos:end].split()[-1])
            files[path] = (
                raw[end + 1 : end + 1 + size]
                .decode("utf-8", errors="replace")
                .splitlines()
            )
            pos = end + size + 2
    return files


def outline(files):
    """Index line numbers and artwork in manuscript input order."""
    lines, assets = {}, {}
    seen = set()

    def walk(path, chapter, counters):
        if path in seen:
            return
        seen.add(path)
        for i, line in enumerate(files.get(path, [])):
            match = re.match(r"\s*\\(section|subsection|input)\{([^}]*)", line)
            if match:
                kind, value = match.groups()
                if kind == "input":
                    walk(
                        "src/" + value.removesuffix(".tex") + ".tex", chapter, counters
                    )
                elif kind == "section":
                    counters[:] = [counters[0] + 1, 0]
                else:
                    counters[1] += 1
            section = chapter
            if chapter.isdigit():
                section += "".join(f".{n}" for n in counters if n)
            lines[path, i] = section
            for asset in re.findall(r"resources/figures/generated/([^}]+)", line):
                assets[f"{FIGURES}/{asset}"] = section

    for path in sorted(files):
        if m := re.fullmatch(r"src/chapters/(\d+)_\w+/main.tex", path):
            walk(path, str(int(m[1])), [0, 0])
    letter = 65
    for line in files.get("src/chapters/appendices/main.tex", []):
        if m := re.match(r"\\input\{(chapters/appendices/[^}]+)\}", line):
            walk("src/" + m[1] + ".tex", "Appendix " + chr(letter), [0, 0])
            letter += 1
    return lines, assets


def activity(root, day):
    """Group changed lines by section. Never send file contents to the browser."""
    start = day.strftime("%Y-%m-%d")
    stop = (day + timedelta(days=1)).isoformat()
    history = git(
        root,
        "log",
        "--first-parent",
        "--format=%H %ct %P",
        "--since-as-filter=" + start + " 00:00:00",
        "--before=" + stop + " 00:00:00",
    )
    groups = defaultdict(set)

    def compare(parent, rev, origin):
        old = sources(root, parent) if parent else {}
        new = sources(root, rev)
        lines, assets = outline(new)
        previous_lines = None

        def relevant(path):
            if rev:
                return True
            file = root / path
            return file.is_file() and date.fromtimestamp(file.stat().st_mtime) == day

        def record(section, path, reason):
            groups[section].add(f"{origin} · {Path(path).name} · {reason}")

        for path, after in new.items():
            before = old.get(path, [])
            if before == after or not relevant(path):
                continue
            counts = defaultdict(int)
            for tag, left, right, lo, hi in SequenceMatcher(
                None, before, after, autojunk=False
            ).get_opcodes():
                if tag == "equal":
                    continue
                if tag == "delete":
                    if previous_lines is None:
                        previous_lines, _ = outline(old)
                    for i in range(left, right):
                        if before[i].strip() and not before[i].lstrip().startswith(
                            ("%", r"\input{")
                        ):
                            section = previous_lines.get(
                                (path, i),
                                "Reading copy"
                                if path.startswith("src/reading/")
                                else "Other manuscript edits",
                            )
                            record(section, path, "removed text")
                    continue
                for i in range(lo, hi):
                    if after[i].strip() and not after[i].lstrip().startswith(
                        ("%", r"\input{")
                    ):
                        section = lines.get(
                            (path, i),
                            "Reading copy"
                            if path.startswith("src/reading/")
                            else "Other manuscript edits",
                        )
                        counts[section] += 1
            for section, n in counts.items():
                record(
                    section,
                    path,
                    f"{n} added or revised line" + ("s" if n != 1 else ""),
                )
        if parent:
            revisions = [parent, rev] if rev else [parent]
            changed = git(
                root, "diff", "--no-renames", "--name-only", *revisions, "--", FIGURES
            ).splitlines()
            if rev is None:
                changed += git(
                    root, "ls-files", "-o", "--exclude-standard", "--", FIGURES
                ).splitlines()
            for path in changed:
                if path in assets and relevant(path):
                    record(assets[path], path, "figure")

    for row in history.splitlines():
        commit, stamp, *parents = row.split()
        if date.fromtimestamp(int(stamp)) == day:
            compare(parents[0] if parents else "", commit, commit[:8])
    if day <= date.today():
        compare("HEAD", None, "Uncommitted")
    return [
        {"section": key, "evidence": sorted(values)}
        for key, values in sorted(groups.items())
    ]
