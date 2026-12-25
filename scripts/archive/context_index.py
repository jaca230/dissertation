#!/usr/bin/env python3
"""Build and query a private, offline index of the dissertation archives."""

import argparse
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup
from tqdm import tqdm

if __package__:
    from . import local_embeddings
else:
    import local_embeddings

ROOT = Path(__file__).resolve().parents[2]
CONTEXT = ROOT / ".context"
DB = CONTEXT / ".index" / "archive.sqlite"
SOURCES = ("elogs", "indico", "pioneerdoc", "github")
EXTENSIONS = {".pdf", ".pptx", ".odp", ".docx", ".vtt", ".txt", ".md", ".html"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS files(path TEXT PRIMARY KEY, stamp INTEGER, size INTEGER, status TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS passages USING fts5(
 title, body, path UNINDEXED, location UNINDEXED, url UNINDEXED, source UNINDEXED,
 tokenize='unicode61 remove_diacritics 2');
CREATE TABLE IF NOT EXISTS owners(path TEXT, passage INTEGER PRIMARY KEY);
CREATE INDEX IF NOT EXISTS owner_path ON owners(path);
"""


def clean(text):
    return " ".join(str(text or "").replace("\x00", " ").split())


def plain(value):
    if isinstance(value, dict):
        value = value.get("content", "")
    return (
        BeautifulSoup(value, "html.parser").get_text(" ", strip=True) if value else ""
    )


def metadata(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if path.name == "entry.json":
        fields = data["fields"]
        title = (
            path.parent.parent.name.replace("+", " ")
            + " #"
            + path.parent.name
            + " "
            + fields.get("Subject", "")
        )
        yield (
            title,
            "entry",
            " ".join([data["header"], *fields.values(), data["text"]]),
            data["url"],
        )
    elif path.name == "document.json":
        sections = data["sections"]
        yield sections[0].splitlines()[-1], "document", " ".join(sections), data["url"]
    elif path.name == "pages.json":
        for url, page in data.items():
            yield url.rstrip("/").split("/")[-1], "event page", page["text"], url
    else:
        kind = "sessions" if path.name == "sessions.json" else "contributions"
        for item in data[kind]:
            speakers = ", ".join(
                s.get("fullName", "") for s in item.get("speakers", [])
            )
            date = (item.get("startDate") or {}).get("date", "")
            text = " ".join(
                [
                    data["title"],
                    date,
                    speakers,
                    plain(item.get("description")),
                    plain(item.get("note")),
                ]
            )
            yield (
                item["title"],
                f"{kind} {item['id']}",
                text,
                item.get("url") or data["url"],
            )


def slides(path):
    with zipfile.ZipFile(path) as archive:

        def xml(name):
            if archive.getinfo(name).file_size > 32_000_000:
                raise ValueError("oversized XML member")
            return ET.fromstring(archive.read(name))

        if path.suffix.lower() == ".pptx":
            # Presentation order can differ from the internal slide filenames.
            rels = {
                r.get("Id"): r.get("Target")
                for r in xml("ppt/_rels/presentation.xml.rels")
            }
            rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
            for i, ref in enumerate(
                xml("ppt/presentation.xml").findall("./{*}sldIdLst/{*}sldId"), 1
            ):
                target = rels[ref.get(rid)]
                slide = xml(
                    target.lstrip("/") if target.startswith("/") else "ppt/" + target
                )
                yield (
                    f"slide {i}",
                    " ".join(t.text or "" for t in slide.iterfind(".//{*}t")),
                )
        elif path.suffix.lower() == ".odp":
            for i, slide in enumerate(xml("content.xml").iterfind(".//{*}page"), 1):
                yield f"slide {i}", " ".join(slide.itertext())
        else:
            yield "document", " ".join(xml("word/document.xml").itertext())


def ocr_page(path, number):
    """Render a single sparse PDF page in memory. Never modify the source."""
    image = subprocess.run(
        [
            "pdftoppm",
            "-f",
            str(number),
            "-l",
            str(number),
            "-singlefile",
            "-gray",
            "-scale-to",
            "1800",
            str(path),
        ],
        capture_output=True,
        check=True,
        timeout=40,
    ).stdout
    text = subprocess.run(
        ["tesseract", "stdin", "stdout", "-l", "eng"],
        input=image,
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},
        capture_output=True,
        check=True,
        timeout=50,
    )
    return clean(text.stdout.decode("utf-8", errors="replace"))


def pdf_pages(path, raw):
    pages = raw.decode("utf-8", errors="replace").split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    for i, text in enumerate(pages, 1):
        label = f"page {i}"
        if sum(c.isalnum() for c in text) < 20:
            try:
                recognized = ocr_page(path, i)
            except (OSError, subprocess.SubprocessError) as error:
                tqdm.write(
                    f"OCR failed for {path.name} page {i}: {error}", file=sys.stderr
                )
            else:
                if len(recognized) > len(clean(text)) and re.search(
                    r"[a-zA-Z]{3}", recognized
                ):
                    label += " (OCR)"
                    text = clean(text) + " " + recognized
        if text.strip():
            yield label, text


def passages(path):
    ext = path.suffix.lower()
    if ext == ".json":
        yield from metadata(path)
        return
    title = path.stem.replace("_", " ")
    if ext == ".pdf":
        raw = subprocess.run(
            ["pdftotext", "-enc", "UTF-8", str(path), "-"],
            capture_output=True,
            timeout=90,
            check=True,
        ).stdout
        for label, text in pdf_pages(path, raw):
            yield title, label, text, ""
    elif ext in {".pptx", ".docx", ".odp"}:
        for label, text in slides(path):
            if text.strip():
                yield title, label, text, ""
    else:
        if path.stat().st_size > 32_000_000:
            raise ValueError("oversized text file")
        text = path.read_text(encoding="utf-8", errors="replace")
        if ext == ".html":
            text = plain(text)
        lines = text.splitlines()
        for i in range(0, len(lines), 40):
            yield title, f"line {i + 1}", " ".join(lines[i : i + 40]), ""


def extract(path):
    try:
        rows = [
            (clean(t), loc, clean(text), url) for t, loc, text, url in passages(path)
        ]
        if rows:
            return "indexed", rows
        return "no text", [(path.stem, "filename", "", "")]
    except (
        OSError,
        subprocess.SubprocessError,
        ValueError,
        KeyError,
        TypeError,
        ET.ParseError,
        zipfile.BadZipFile,
        RuntimeError,
    ) as exc:
        return type(exc).__name__, [(path.stem, "filename", "", "")]


def github_docs(root):
    """Only index tracked documentation in live clones, never .git or local extras."""
    for repo in sorted((root / "github").glob("*")):
        if (
            repo.name.startswith(".")
            or repo.is_symlink()
            or not (repo / ".git").is_dir()
        ):
            continue
        files = subprocess.run(
            ["git", "ls-files", "-z"], cwd=repo, check=True, capture_output=True
        ).stdout
        for name in files.split(b"\0"):
            path = repo / os.fsdecode(name)
            # Raw calibration tables dominate numeric matches without adding prose.
            if name.startswith(b"resources/calib/") and path.suffix.lower() == ".txt":
                continue
            if name.startswith(b"docs/latex/") and (repo / "docs/html").is_dir():
                continue
            if name.startswith(b"site/") and (repo / "mkdocs.yml").is_file():
                continue
            if path.suffix.lower() not in EXTENSIONS | {".tex", ".rst"}:
                continue
            if (
                not path.is_file()
                or path.is_symlink()
                or not path.resolve().is_relative_to(repo.resolve())
            ):
                continue
            stat = path.stat()
            if stat.st_size <= 32_000_000:
                yield (
                    path.relative_to(root).as_posix(),
                    (stat.st_mtime_ns, stat.st_size),
                )


def scan(root):
    for source in SOURCES:
        if source == "github":
            yield from github_docs(root)
            continue
        for path in (root / source).rglob("*"):
            if not path.is_file() or path.is_symlink():
                continue
            rel = path.relative_to(root)
            metadata_file = (
                source == "elogs"
                and len(rel.parts) == 4
                and path.name == "entry.json"
                or source == "pioneerdoc"
                and len(rel.parts) == 3
                and path.name == "document.json"
                or source == "indico"
                and len(rel.parts) == 3
                and path.name in {"event.json", "sessions.json", "pages.json"}
            )
            if metadata_file or path.suffix.lower() in EXTENSIONS:
                stat = path.stat()
                yield rel.as_posix(), (stat.st_mtime_ns, stat.st_size)


def remove(db, path):
    db.execute(
        "DELETE FROM passages WHERE rowid IN (SELECT passage FROM owners WHERE path=?)",
        (path,),
    )
    db.execute("DELETE FROM owners WHERE path=?", (path,))
    db.execute("DELETE FROM files WHERE path=?", (path,))


def build(db, root, force=False):
    db.executescript(SCHEMA)
    old = {
        p: (stamp, size)
        for p, stamp, size in db.execute(
            "SELECT path,stamp,size FROM files WHERE status IN ('indexed','no text')"
        )
    }
    current = dict(scan(root))
    first_ocr = db.execute("PRAGMA user_version").fetchone()[0] < 1
    changed = [
        p
        for p in current
        if force
        or old.get(p) != current[p]
        or (first_ocr and p.lower().endswith(".pdf"))
    ]
    if any(path.lower().endswith(".pdf") for path in changed):
        for program in ("pdftotext", "pdftoppm", "tesseract"):
            if not shutil.which(program):
                raise ValueError(
                    f"Missing {program}. Activate the updated dissertation-tools environment."
                )
    previous = {r[0] for r in db.execute("SELECT path FROM files")}
    removed = previous - current.keys()
    for path in removed:
        remove(db, path)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = pool.map(extract, (root / path for path in changed))
        progress = tqdm(
            zip(changed, results), total=len(changed), unit="file", disable=None
        )
        for number, (path, (status, rows)) in enumerate(progress, 1):
            if progress.disable and number % 100 == 0:
                print(f"Extracted {number}/{len(changed)} files", flush=True)
            if path in previous:
                remove(db, path)
            db.execute(
                "INSERT INTO files VALUES(?,?,?,?)", (path, *current[path], status)
            )
            for title, location, text, url in rows:
                if path.startswith("github/"):
                    title = path.split("/")[1] + " / " + title
                row = db.execute(
                    "INSERT INTO passages VALUES(?,?,?,?,?,?)",
                    (title, text, path, location, url, path.split("/")[0]),
                )
                db.execute("INSERT INTO owners VALUES(?,?)", (path, row.lastrowid))
    db.execute("PRAGMA user_version=1")
    db.commit()
    print(
        f"{len(changed)} updated, {len(current) - len(changed)} unchanged, {len(removed)} removed"
    )
    print(dict(db.execute("SELECT status,count(*) FROM files GROUP BY status")))
    print(db.execute("SELECT count(*) FROM passages").fetchone()[0], "passages")


def search(db, query, source=None, limit=8, phrase=False):
    terms = re.findall(r"\w+", query.replace("_", " "))
    if not terms:
        raise ValueError("Enter at least one search term.")
    match = (
        '"' + " ".join(terms) + '"'
        if phrase
        else " AND ".join(f'"{word}"' for word in terms)
    )
    sql = """SELECT rowid AS id,source,title,path,location,url,
        snippet(passages,1,'','',' … ',42) AS excerpt
        FROM passages WHERE passages MATCH ?"""
    params = [match]
    if source:
        sql += " AND source=?"
        params.append(source)
    sql += " ORDER BY bm25(passages, 2.0, 1.0), rowid LIMIT ?"
    return db.execute(sql, [*params, limit])


def ranked(db, query, source, limit, mode, phrase):
    if not query.strip():
        raise ValueError("Enter a search query.")
    if mode == "keyword":
        return search(db, query, source, limit, phrase)
    if phrase:
        raise ValueError("--phrase is for keyword search.")
    if mode == "semantic":
        return local_embeddings.nearest(db, query, source, limit)
    # Reciprocal rank fusion combines lexical and semantic rankings without
    # treating BM25 values and cosine similarities as comparable scores.
    depth = max(40, limit * 3)
    combined = {}
    scores = {}
    for results in (
        search(db, query, source, depth),
        local_embeddings.nearest(db, query, source, depth),
    ):
        for rank, row in enumerate(results, 1):
            pid = row["id"]
            combined.setdefault(pid, row)
            scores[pid] = scores.get(pid, 0) + 1 / (20 + rank)
    return [combined[k] for k in sorted(scores, key=scores.get, reverse=True)[:limit]]


def source_url(path):
    if path.parts[0] == "github":
        repo = path.parts[1]
        return f"https://github.com/jaca230/{repo}/blob/HEAD/{quote('/'.join(path.parts[2:]))}"
    if path.parts[0] == "elogs":
        parent = CONTEXT / path.parent.parent / "entry.json"
        key = "attachments"
    elif path.parts[0] == "pioneerdoc":
        parent = CONTEXT / path.parent / "document.json"
        key = "files"
    else:
        parent = CONTEXT / path.parent.parent / "files.json"
        key = None
    if not parent.is_file():
        return ""
    data = json.loads(parent.read_text(encoding="utf-8"))
    if key == "attachments":
        return data[key].get(path.name, data.get("url", ""))
    if key == "files":
        return next(
            (
                url
                for url, info in data[key].items()
                if info.get("filename") == path.name
            ),
            data["url"],
        )
    return data.get(path.name.split("_")[0], {}).get("url", "")


def stats(db):
    print(
        "File extraction:",
        dict(db.execute("SELECT status,count(*) FROM files GROUP BY status")),
    )
    print(
        "Passages by source:",
        dict(db.execute("SELECT source,count(*) FROM passages GROUP BY source")),
    )
    pages, files = db.execute(
        "SELECT count(*),count(distinct path) FROM passages WHERE location LIKE 'page % (OCR)'"
    ).fetchone()
    print(f"OCR: {pages} pages in {files} PDFs")
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='vectors'").fetchone():
        count, passages = db.execute(
            "SELECT count(*),count(distinct passage) FROM vectors"
        ).fetchone()
        total = db.execute("SELECT count(*) FROM owners").fetchone()[0]
        print(f"Semantic index: {count} vectors for {passages}/{total} passages")
    else:
        print("Semantic index has not been built.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser(
        "setup-model", help="download and verify MiniLM for local inference"
    )
    commands.add_parser("stats", help="show source, OCR and embedding counts")
    update = commands.add_parser(
        "build", help="update changed files and prune removed files"
    )
    update.add_argument("--force", action="store_true", help="re-extract every file")
    find = commands.add_parser("search", help="rank passages containing all terms")
    find.add_argument("query")
    find.add_argument(
        "--mode", choices=("keyword", "semantic", "hybrid"), default="keyword"
    )
    find.add_argument(
        "--phrase", action="store_true", help="require adjacent words in order"
    )
    find.add_argument("--source", choices=SOURCES)
    find.add_argument("--limit", type=int, default=8)
    show = commands.add_parser(
        "show", help="read a full passage by current search result ID"
    )
    show.add_argument("id", type=int)
    for command in (find, show):
        command.add_argument("--json", action="store_true", help="emit JSON Lines")
    args = parser.parse_args()
    os.umask(0o077)
    if args.command == "setup-model":
        local_embeddings.setup()
        return
    if args.command == "build":
        DB.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(DB) as db:
            build(db, CONTEXT, args.force)
            if local_embeddings.ready():
                local_embeddings.build_vectors(db)
        return
    if not DB.exists():
        parser.error("Run make index first.")
    with sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        if args.command == "stats":
            stats(db)
            return
        if args.command == "search":
            if args.limit < 1:
                parser.error("Use a positive --limit.")
            rows = ranked(
                db, args.query, args.source, args.limit, args.mode, args.phrase
            )
        else:
            rows = db.execute(
                "SELECT rowid AS id,source,title,path,location,url,body AS excerpt FROM passages WHERE rowid=?",
                (args.id,),
            )
        found = False
        for row in rows:
            found = True
            result = dict(row)
            path = Path(result["path"])
            result["path"] = ".context/" + str(path)
            result["url"] = result["url"] or source_url(path)
            if args.json:
                print(json.dumps(result, ensure_ascii=False))
            else:
                print(
                    f"[{row['id']}] {row['title']} ({row['location']})\n{result['path']}\n{row['excerpt']}\n{result['url']}\n"
                )
        if not found:
            print("No matches.", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (OSError, sqlite3.Error, ValueError) as exc:
        sys.exit(str(exc))
