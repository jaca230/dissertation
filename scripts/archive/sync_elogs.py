#!/usr/bin/env python3
"""Mirror readable PIONEER ELOG entries and attachments into .context/elogs."""

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import unquote, unquote_plus, urljoin, urlsplit

import requests
from bs4 import BeautifulSoup
from dotenv import dotenv_values
from tqdm import tqdm

if __package__:
    from .download_limits import (
        REQUEST_INTERVAL,
        Excluded,
        Limits,
        RateLimited,
        check_rate_limit,
        parse_args,
    )
else:
    from download_limits import (
        REQUEST_INTERVAL,
        Excluded,
        Limits,
        RateLimited,
        check_rate_limit,
        parse_args,
    )

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / ".context" / "elogs"
BASE = "https://maxwell.npl.washington.edu/elog/pioneer/"


class SyncError(Exception):
    pass


class LoginError(SyncError):
    pass


def credentials():
    values = dotenv_values(ROOT / ".env", interpolate=False)
    pair = tuple(
        os.getenv(key) or values.get(key) for key in ("ELOG_USERNAME", "ELOG_PASSWORD")
    )
    if not all(pair):
        raise LoginError(
            "Fill in ELOG_USERNAME and ELOG_PASSWORD in the repository's .env file."
        )
    return pair


def books(index):
    result = {}
    for link in index.select(".sellogbook a[href]"):
        slug = link["href"]
        if not re.fullmatch(r"[A-Za-z0-9_+@.-]+", slug) or slug in (".", ".."):
            raise SyncError(f"Unexpected logbook path {slug!r}")
        count = link.find_parent("tr").select_one(".selentries")
        result[slug] = int(count.get_text(strip=True))
    if not result:
        raise SyncError("No logbooks found. Check the index format.")
    return result


def entry_ids(page, book):
    ids = set()
    for link in page.select(".list1 a[href], .list2 a[href], .listdraft a[href]"):
        path = urlsplit(urljoin(book, link["href"])).path
        parent, _, number = path.rpartition("/")
        if (
            unquote_plus(parent + "/") == unquote_plus(urlsplit(book).path)
            and number.isdigit()
        ):
            ids.add(int(number))
    return ids


def parse_entry(page, url):
    header = page.select_one(".attribhead")
    body = page.select_one(".messageframe, .messagepre")
    if (
        not header
        or not header.find("b")
        or header.b.get_text(strip=True) != url.split("/")[-1]
    ):
        raise SyncError(f"Unexpected entry page at {url}")
    fields = {}
    attachments = {}
    for label in page.select(".attribname"):
        value = label.find_next_sibling("td", class_="attribvalue")
        if not value:
            continue
        key = label.get_text(strip=True).rstrip(":")
        fields[key] = value.get_text(" ", strip=True)
        if key.lower().startswith("attachment"):
            link = value.select_one("a[href]")
            if not link:
                raise SyncError(f"Missing attachment link at {url}")
            target = urljoin(url, link["href"])
            relative = target.removeprefix(url.rsplit("/", 1)[0] + "/")
            if not re.fullmatch(r"\d{6}_\d{6}[/_][^/?#]+", relative):
                raise SyncError(f"Unexpected attachment path at {url}")
            name = re.sub(r"[^\w. -]", "_", unquote(relative))
            if name in attachments and attachments[name] != target:
                raise SyncError(f"Attachment filename collision at {url}")
            attachments[name] = target
    if body is None and not attachments:
        raise SyncError(f"No message or attachments found at {url}")
    return {
        "url": url,
        "header": header.get_text(" ", strip=True),
        "fields": fields,
        "text": body.get_text("\n", strip=True) if body else "",
        "html": body.decode_contents() if body else "",
        "attachments": attachments,
    }


def size(n):
    return tqdm.format_sizeof(n, suffix="B", divisor=1024)


def progress(*args, **kwargs):
    return tqdm(*args, **kwargs, dynamic_ncols=True, leave=False, disable=None)


def status(message):
    tqdm.write(message, file=sys.stderr)
    sys.stderr.flush()


class Client:
    def __init__(self, session, limits=None):
        self.limits = limits or Limits()
        self.session = session
        self.last = 0
        self.requests = self.logins = self.downloaded = self.attachments = 0
        self.saved = self.skipped = 0

    def totals(self):
        return (
            f"{self.saved} saved, {self.skipped} skipped, {self.attachments} attachments, {self.limits.excluded} excluded | "
            f"{size(self.downloaded)} downloaded | {self.requests} requests, "
            f"{self.logins} login attempts"
        )

    def request(self, url, files=None):
        time.sleep(max(0, self.last + REQUEST_INTERVAL - time.monotonic()))
        self.last = time.monotonic()
        self.requests += 1
        response = self.session.request(
            "POST" if files else "GET",
            url,
            files=files,
            timeout=(10, 90),
            allow_redirects=False,
            stream=True,
        )
        check_rate_limit(response)
        if response.status_code >= 400 or (not files and response.status_code != 200):
            response.close()
            raise SyncError(f"HTTP {response.status_code} at {url}")
        return response

    def page(self, url):
        with self.request(url) as response:
            self.downloaded += len(response.content)
            return BeautifulSoup(
                response.content, "html.parser", from_encoding=response.encoding
            )

    def summary(self, book):
        url = book + "?mode=summary&npp=100"
        page = self.page(url)
        if page.select_one('input[name="upassword"]'):
            username, password = credentials()
            files = {
                "redir": (None, "?mode=summary&npp=100"),
                "uname": (None, username),
                "upassword": (None, password),
            }
            # Never forward the login POST to a redirect destination.
            self.logins += 1
            status(
                f"Signing in for {book.split('/')[-2]} (login attempt {self.logins})"
            )
            try:
                with self.request(book, files) as response:
                    self.downloaded += len(response.content)
            except (SyncError, requests.RequestException) as error:
                raise LoginError(
                    f"Login request failed at {book}. Stopping."
                ) from error
            page = self.page(url)
            if page.select_one('input[name="upassword"]'):
                raise LoginError(
                    f"Login failed or access denied at {book}. Check .env and permissions."
                )
        return page

    def download(self, url, path):
        self.limits.check(path.name)
        temp = path.parent / ".download.part"
        try:
            with self.request(url) as response, temp.open("wb") as output:
                self.limits.check_headers(response, path.name)
                length = response.headers.get("Content-Length", "")
                total = (
                    int(length)
                    if length.isdigit() and not response.headers.get("Content-Encoding")
                    else None
                )
                with progress(
                    desc=path.name[-32:],
                    total=total,
                    unit="B",
                    unit_scale=True,
                    unit_divisor=1024,
                ) as transfer:
                    for chunk in response.iter_content(128 * 1024):
                        self.downloaded += len(chunk)
                        self.limits.check(path.name, output.tell() + len(chunk))
                        output.write(chunk)
                        transfer.set_postfix_str(
                            f"{size(self.downloaded)} total", refresh=False
                        )
                        transfer.update(len(chunk))
            with temp.open("rb") as stream:
                prefix = stream.read(16384).lower()
            if not prefix or b"upassword" in prefix or b"<title>elog error" in prefix:
                raise SyncError(f"Empty attachment or ELOG error at {url}")
            temp.replace(path)
            self.attachments += 1
        finally:
            temp.unlink(missing_ok=True)


def sync_book(client, slug, count, refresh):
    book = BASE + slug + "/"
    start = client.downloaded
    page = client.summary(book)
    ids = set()
    for number in range(1, count + 1):
        if number > 1:
            status(
                f"  Reading summary page {number} ({len(ids)}/{count} entries found)"
            )
            page = client.page(book + f"page{number}?mode=summary&npp=100")
        found = entry_ids(page, book)
        if not found - ids:
            break
        ids.update(found)
        if len(ids) >= count:
            break
    updated = 0
    with progress(sorted(ids), desc="Checking files", unit="entry") as entries:
        for number in entries:
            folder = DEST / slug / str(number)
            target = folder / "entry.json"
            if target.exists() and not refresh:
                saved = json.loads(target.read_text(encoding="utf-8"))
                if all(
                    (folder / "attachments" / name).is_file()
                    or client.limits.blocks_name(name)
                    for name in saved["attachments"]
                ):
                    client.skipped += 1
                    continue
            entries.set_description(f"Entry #{number}")
            url = book + str(number)
            record = parse_entry(client.page(url), url)
            folder.mkdir(parents=True, exist_ok=True)
            for name, source in record["attachments"].items():
                path = folder / "attachments" / name
                path.parent.mkdir(exist_ok=True)
                if refresh or not path.exists():
                    try:
                        client.download(source, path)
                    except Excluded as exc:
                        client.limits.report(name, exc)
            temp = target.with_suffix(".tmp")
            temp.write_text(
                json.dumps(record, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            temp.replace(target)
            updated += 1
            client.saved += 1
            entries.set_postfix_str(f"{size(client.downloaded)} total", refresh=False)
    status(
        f"  {updated} saved, {len(ids) - updated} already present, {size(client.downloaded - start)} downloaded"
    )
    if len(ids) != count:
        raise SyncError(
            f"Found {len(ids)} of {count} advertised entries in {slug}. Check access or rerun."
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--list", action="store_true", help="show logbooks without signing in"
    )
    parser.add_argument(
        "--book", action="append", help="restrict to a listed logbook slug (repeatable)"
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="redownload existing entries and attachments",
    )
    args = parse_args(parser)
    os.umask(0o077)
    failed = False
    with requests.Session() as session:
        client = Client(session, Limits(args.max_file_mb, args.include_mp4))
        status("Reading PIONEER logbook index...")
        index = books(client.page(BASE))
        for slug in args.book or []:
            if slug not in index:
                parser.error(
                    f"Unknown logbook {slug!r}. Use --list for available names."
                )
        selected = [
            (slug, count)
            for slug, count in index.items()
            if not args.book or slug in args.book
        ]
        status(
            f"{len(selected)} logbooks, {sum(count for _, count in selected)} entries"
        )
        if args.list:
            for slug, count in selected:
                print(f"{slug}  {count}")
            status(f"Index downloaded ({size(client.downloaded)}, no login)")
            return 0
        try:
            with progress(selected, desc="Logbooks", unit="book") as bar:
                for slug, count in bar:
                    status(f"{slug} ({count} entries)")
                    if not count:
                        continue
                    try:
                        sync_book(client, slug, count, args.refresh)
                    except LoginError:
                        raise
                    except (SyncError, requests.RequestException) as error:
                        status(f"{slug}: {error}")
                        failed = True
                    bar.set_postfix_str(
                        f"{size(client.downloaded)} | {client.logins} logins"
                    )
        finally:
            status(client.totals())
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        RateLimited,
        SyncError,
        requests.RequestException,
        OSError,
        ValueError,
    ) as error:
        sys.exit(str(error))
