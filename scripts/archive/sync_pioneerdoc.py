#!/usr/bin/env python3
"""Archive linked documents from the PIONEER Document Database."""

import argparse
import json
import os
import re
import sys
import time
from email.message import Message
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup
from dotenv import dotenv_values
from tqdm import tqdm

if __package__:
    from .download_limits import REQUEST_INTERVAL, Excluded, Limits, parse_args
else:
    from download_limits import REQUEST_INTERVAL, Excluded, Limits, parse_args

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / ".context" / "pioneerdoc"
BASE = "https://pioneer.npl.washington.edu/pioneerdoc/"
LOGIN = BASE + "login"
DASHBOARD = BASE + "dashboard"


class ArchiveError(Exception):
    pass


class StopSync(ArchiveError):
    pass


def credentials():
    values = dotenv_values(ROOT / ".env", interpolate=False)
    email, password = (
        os.getenv(k) or values.get(k)
        for k in ("PIONEERDOC_EMAIL", "PIONEERDOC_PASSWORD")
    )
    if not email or not password:
        raise ArchiveError(
            "Set PIONEERDOC_EMAIL and PIONEERDOC_PASSWORD in the repository .env file."
        )
    return email, password


class Client:
    def __init__(self, session, limits=None):
        self.limits = limits or Limits()
        self.session = session
        self.last = self.received = 0
        self.saved = self.skipped = 0

    def request(self, url, data=None):
        if not url.startswith(BASE) or (data is not None and url != LOGIN):
            raise ArchiveError("Refusing a request outside PIONEER Doc.")
        time.sleep(max(0, self.last + REQUEST_INTERVAL - time.monotonic()))
        self.last = time.monotonic()
        response = self.session.request(
            "POST" if data else "GET",
            url,
            data=data,
            timeout=(15, 120),
            stream=True,
            allow_redirects=False,
        )
        if response.status_code != 200 and not (
            data and response.status_code in (302, 303)
        ):
            response.close()
            if response.is_redirect or response.status_code in (401, 419, 429):
                raise StopSync(
                    f"HTTP {response.status_code}. Check login or rate limits and rerun later to resume."
                )
            raise ArchiveError(
                f"HTTP {response.status_code}. Check sign-in and document access."
            )
        return response

    def page(self, url):
        with self.request(url) as response:
            self.received += len(response.content)
            return BeautifulSoup(response.content, "html.parser", from_encoding="utf-8")

    def login(self):
        email, password = credentials()
        form = self.page(LOGIN).select_one('form[method="POST" i] input[name="_token"]')
        if not form or not form.get("value"):
            raise ArchiveError("PIONEER Doc login form has changed.")
        with self.request(
            LOGIN, {"_token": form["value"], "email": email, "password": password}
        ) as response:
            if (
                response.status_code == 200
                or urljoin(LOGIN, response.headers.get("Location", "")) == LOGIN
            ):
                raise ArchiveError(
                    "PIONEER Doc sign-in failed. Check .env and account access."
                )
        dashboard = self.page(DASHBOARD)
        if dashboard.select_one("input[type=password]"):
            raise ArchiveError("Sign-in did not reach the dashboard.")
        return dashboard


def write_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    temp.replace(path)


CATALOG = BASE + "documents"


def catalog_page(page):
    found = {}
    for row in page.select("tr"):
        links = [a["href"] for a in row.select("a[href]")]
        links.extend(re.findall(r"window.location='([^']+)'", row.get("onclick", "")))
        for link in links:
            url = urljoin(CATALOG, link)
            if re.fullmatch(re.escape(CATALOG) + r"/[0-9]+", url):
                found[url.split("/")[-1]] = [
                    td.get_text(" ", strip=True) for td in row.select("td")
                ]
    count = re.search(r"of\s+([\d,]+)\s+results?", page.get_text(" ", strip=True))
    if not found or not count:
        raise ArchiveError("Unexpected document catalog layout.")
    return found, int(count[1].replace(",", ""))


def catalog(client):
    page = client.page(CATALOG)
    records, total = catalog_page(page)
    with tqdm(total=total, desc="Catalog", unit="doc", disable=None) as bar:
        bar.update(len(records))
        number = 1
        while len(records) < total:
            number += 1
            url = f"{CATALOG}?page={number}"
            if not any(
                urljoin(CATALOG, a["href"]) == url for a in page.select("a[href]")
            ):
                break
            page = client.page(url)
            batch, count = catalog_page(page)
            if count != total or not batch.keys().isdisjoint(records):
                raise ArchiveError("Catalog changed during sync. Rerun to update.")
            records.update(batch)
            bar.update(len(batch))
    if len(records) != total:
        raise ArchiveError(f"Only {len(records)} of {total} catalog records found.")
    return records


def download(client, url, folder):
    file_id = url.split("/")[-1]
    temp = folder / ".download.part"
    try:
        with client.request(url) as response:
            headers = Message()
            headers["Content-Disposition"] = response.headers.get(
                "Content-Disposition", ""
            )
            if (
                "text/html" in response.headers.get("Content-Type", "")
                and headers.get_content_disposition() != "attachment"
            ):
                raise ArchiveError("Received HTML instead of a file.")
            name = headers.get_filename() or "attachment"
            safe = re.sub(r"[^\w. -]", "_", name)[-100:]
            filename = f"{file_id}_{safe}"
            client.limits.check_headers(response, filename)
            length = response.headers.get("Content-Length", "")
            size = (
                int(length)
                if length.isdigit() and not response.headers.get("Content-Encoding")
                else None
            )
            with (
                temp.open("wb") as stream,
                tqdm(
                    total=size,
                    unit="B",
                    unit_scale=True,
                    desc=filename[-32:],
                    disable=None,
                    leave=False,
                ) as bar,
            ):
                for chunk in response.iter_content(256 * 1024):
                    client.received += len(chunk)
                    client.limits.check(filename, stream.tell() + len(chunk))
                    stream.write(chunk)
                    bar.update(len(chunk))
        saved = temp.stat().st_size
        if not saved or (size is not None and size != saved):
            raise ArchiveError(f"Incomplete file {file_id}")
        temp.replace(folder / filename)
        return {"filename": filename, "size": saved}
    finally:
        temp.unlink(missing_ok=True)


def document(page, doc):
    url = f"{CATALOG}/{doc}"
    cards = page.select("main .card")
    if not cards or not re.search(
        rf"Doc\s*#\s*{doc}\b", cards[0].get_text(" ", strip=True)
    ):
        raise ArchiveError(f"Unexpected page for document {doc}")
    files = {}
    links = []
    for card in cards:
        for a in card.select("a[href]"):
            target = urljoin(url, a["href"])
            if re.fullmatch(re.escape(url) + r"/files/[0-9]+", target):
                files[target] = {}
            elif urlsplit(target).scheme in ("https", "http") and not target.startswith(
                BASE
            ):
                links.append(target)
    return {
        "url": url,
        "sections": [card.get_text("\n", strip=True) for card in cards],
        "links": links,
        "files": files,
    }


def sync_doc(client, doc, args):
    folder = DEST / doc
    folder.mkdir(exist_ok=True)
    path = folder / "document.json"
    record = document(client.page(f"{CATALOG}/{doc}"), doc)
    existing = (
        json.loads(path.read_text(encoding="utf-8"))["files"] if path.exists() else {}
    )
    for url in record["files"]:
        record["files"][url] = existing.get(url, {})
    write_json(path, record)
    if args.metadata_only:
        return
    for url, info in record["files"].items():
        if info and not args.refresh:
            file = folder / info["filename"]
            if file.is_file() and file.stat().st_size == info["size"]:
                client.skipped += 1
                continue
        try:
            record["files"][url] = download(client, url, folder)
        except Excluded as exc:
            client.limits.report(url.split("/")[-1], exc)
            continue
        write_json(path, record)
        client.saved += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument(
        "--list", action="store_true", help="save and print the catalog only"
    )
    options.add_argument(
        "--metadata-only",
        action="store_true",
        help="save document details without files",
    )
    options.add_argument(
        "--refresh", action="store_true", help="replace existing downloads"
    )
    parser.add_argument(
        "--doc",
        type=int,
        action="append",
        help="use a document ID from the saved catalog (repeatable)",
    )
    args = parse_args(parser)
    os.umask(0o077)
    DEST.mkdir(parents=True, exist_ok=True)
    index = DEST / "index.json"
    with requests.Session() as session:
        client = Client(session, Limits(args.max_file_mb, args.include_mp4))
        print("Signing in to PIONEER Doc...", flush=True)
        client.login()
        if args.doc and index.exists() and not args.list:
            records = json.loads(index.read_text(encoding="utf-8"))
        else:
            records = catalog(client)
            write_json(index, records)
        docs = list(dict.fromkeys(map(str, args.doc))) if args.doc else list(records)
        if not records.keys() >= set(docs):
            raise ArchiveError("Unknown document ID. Refresh the catalog with --list.")
        print(f"{len(docs)} documents selected", flush=True)
        if args.list:
            for doc in docs:
                print(doc, records[doc][1].splitlines()[0])
            return
        failures = []
        with tqdm(docs, unit="doc", desc="Documents", disable=None) as bar:
            for number, doc in enumerate(bar, 1):
                if bar.disable and (number == 1 or number % 20 == 0):
                    print(
                        f"Document {number}/{len(docs)} | {client.saved} files saved, {client.received / 1e6:.1f} MB downloaded",
                        flush=True,
                    )
                bar.set_description(f"Doc #{doc}")
                try:
                    sync_doc(client, doc, args)
                except StopSync:
                    raise
                except (ArchiveError, requests.RequestException) as exc:
                    tqdm.write(f"Doc #{doc}: {exc}", file=sys.stderr)
                    failures.append(doc)
                bar.set_postfix_str(
                    f"{client.received / 1e6:.1f} MB total, {client.saved} files"
                )
        print(
            f"{client.saved} files saved, {client.skipped} skipped, {client.limits.excluded} excluded, {client.received / 1e6:.2f} MB downloaded"
        )
        if failures:
            raise ArchiveError("Incomplete documents: " + ", ".join(failures))


if __name__ == "__main__":
    try:
        main()
    except (ArchiveError, requests.RequestException, OSError, ValueError) as error:
        sys.exit(str(error))
