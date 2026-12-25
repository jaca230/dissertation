#!/usr/bin/env python3
"""Archive PIONEER meetings from PSI Indico."""

import argparse
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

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
DEST = ROOT / ".context" / "indico"
HOST = "https://indico.psi.ch"
EVENTS = ("15146", "16005", "16647", "17617", "17600", "18715")


class ArchiveError(Exception):
    pass


def objects(value):
    if isinstance(value, dict):
        yield value
        value = value.values()
    elif not isinstance(value, list):
        return
    for child in value:
        yield from objects(child)


def files_for(event, data):
    files = {}
    for item in objects(data):
        if item.get("_type") == "LocalFile":
            url = item["url"]
            name = item["fileName"]
        elif item.get("_type") == "attachment" and item.get("type") == "file":
            url = item["download_url"]
            name = item["filename"]
        else:
            continue
        key = str(item["id"])
        if (
            not key.isdecimal()
            or not url.startswith(f"{HOST}/event/{event}/")
            or "/attachments/" not in url
        ):
            raise ArchiveError(f"Unexpected attachment reference in event {event}")
        if key in files and item["_type"] == "LocalFile":
            continue
        filename = key + "_" + re.sub(r"[^\w. -]", "_", name)[-100:]
        files[key] = {
            "url": url,
            "filename": filename,
            "size": item.get("size"),
            "checksum": item.get("checksum"),
        }
    return files


def write_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    temp.replace(path)


def valid(path, info):
    if not path.is_file() or not path.stat().st_size:
        return False
    if info["size"] is not None and path.stat().st_size != info["size"]:
        return False
    if info["checksum"]:
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "md5").hexdigest() == info["checksum"]
    return True


class Client:
    def __init__(self, session, limits=None):
        self.limits = limits or Limits()
        self.session = session
        self.last = self.received = self.saved = self.skipped = 0

    def get(self, url):
        if not url.startswith(HOST + "/"):
            raise ArchiveError("Refusing a non-PSI URL")
        time.sleep(max(0, self.last + REQUEST_INTERVAL - time.monotonic()))
        self.last = time.monotonic()
        response = self.session.get(
            url, stream=True, timeout=(15, 120), allow_redirects=False
        )
        check_rate_limit(response)
        if response.status_code != 200:
            response.close()
            raise ArchiveError(
                f"HTTP {response.status_code} at {url}. Check permissions and token scopes."
            )
        return response

    def read(self, url):
        with self.get(url) as response:
            self.received += len(response.content)
            return response.content

    def export(self, event, detail):
        raw = self.read(f"{HOST}/export/event/{event}.json?detail={detail}")
        results = json.loads(raw).get("results", [])
        if not results or str(results[0]["id"]) != event:
            raise ArchiveError(
                "No accessible export. Check INDICO_TOKEN and event access."
            )
        return results[0]

    def pages(self, event):
        base = f"{HOST}/event/{event}/"
        root = BeautifulSoup(self.read(base), "html.parser")
        links = {urljoin(base, a["href"]) for a in root.select("a[href]")}
        pages = {}
        for url in [base] + sorted(
            link for link in links if link.startswith(base + "page/")
        ):
            soup = root if url == base else BeautifulSoup(self.read(url), "html.parser")
            content = soup.select_one(".page-content")
            if not content:
                raise ArchiveError(f"Unexpected page at {url}")
            pages[url] = {
                "text": content.get_text("\n", strip=True),
                "links": [urljoin(url, a["href"]) for a in content.select("a[href]")],
            }
        return pages

    def download(self, path, info):
        self.limits.check(path.name, info["size"])
        temp = path.with_suffix(path.suffix + ".part")
        try:
            with self.get(info["url"]) as response:
                self.limits.check_headers(response, path.name)
                if "text/html" in response.headers.get(
                    "Content-Type", ""
                ) and path.suffix.lower() not in (".htm", ".html"):
                    raise ArchiveError("Unexpected HTML instead of an attachment")
                total = (
                    info["size"]
                    or int(response.headers.get("Content-Length") or 0)
                    or None
                )
                with (
                    temp.open("wb") as output,
                    tqdm(
                        total=total,
                        desc=path.name[-34:],
                        unit="B",
                        unit_scale=True,
                        leave=False,
                        disable=None,
                    ) as bar,
                ):
                    for chunk in response.iter_content(256 * 1024):
                        self.received += len(chunk)
                        self.limits.check(path.name, output.tell() + len(chunk))
                        output.write(chunk)
                        bar.update(len(chunk))
            if not valid(temp, info):
                raise ArchiveError(f"Size or checksum mismatch for {path.name}")
            temp.replace(path)
            self.saved += 1
        finally:
            temp.unlink(missing_ok=True)


def sync(client, event, args):
    folder = DEST / event
    data = client.export(event, "contributions")
    timetable = client.export(event, "sessions")
    files = files_for(event, [data, timetable])
    size = sum(item["size"] or 0 for item in files.values())
    tqdm.write(
        f"{event} {data['title']} | {len(data['contributions'])} contributions, {len(files)} files, {size / 1e6:.1f} MB known"
    )
    if args.list:
        return True
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder / "event.json", data)
    write_json(folder / "sessions.json", timetable)
    write_json(folder / "files.json", files)
    success = True
    try:
        write_json(folder / "pages.json", client.pages(event))
    except (ArchiveError, requests.RequestException) as error:
        tqdm.write(f"{event} pages: {error}", file=sys.stderr)
        success = False
    if args.metadata_only:
        return success
    (folder / "files").mkdir(exist_ok=True)
    with tqdm(
        files.values(), desc=event, unit="file", disable=None, leave=False
    ) as bar:
        for info in bar:
            path = folder / "files" / info["filename"]
            if not args.refresh and valid(path, info):
                client.skipped += 1
                continue
            try:
                client.download(path, info)
            except Excluded as exc:
                client.limits.report(path.name, exc)
            except (ArchiveError, requests.RequestException) as error:
                tqdm.write(f"{event} {path.name}: {error}", file=sys.stderr)
                success = False
            bar.set_postfix_str(f"{client.received / 1e6:.1f} MB total")
    return success


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--event",
        action="append",
        choices=EVENTS,
        help="restrict to one event (repeatable)",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--list", action="store_true", help="preview file counts without saving"
    )
    mode.add_argument(
        "--metadata-only", action="store_true", help="skip attachment downloads"
    )
    mode.add_argument(
        "--refresh", action="store_true", help="replace previously downloaded files"
    )
    args = parse_args(parser)
    os.umask(0o077)
    token = os.getenv("INDICO_TOKEN") or dotenv_values(
        ROOT / ".env", interpolate=False
    ).get("INDICO_TOKEN")
    failed = []
    with requests.Session() as session:
        if token:
            session.headers["Authorization"] = f"Bearer {token}"
        print(
            "Using PSI Indico token"
            if token
            else "Public access only (INDICO_TOKEN unset)",
            flush=True,
        )
        client = Client(session, Limits(args.max_file_mb, args.include_mp4))
        for event in tqdm(
            args.event or EVENTS, unit="event", desc="Indico", disable=None
        ):
            try:
                if sync(client, event, args):
                    continue
            except (
                ArchiveError,
                requests.RequestException,
                ValueError,
                KeyError,
            ) as error:
                tqdm.write(f"{event}: {error}", file=sys.stderr)
            failed.append(event)
        print(
            f"{client.saved} files saved, {client.skipped} skipped, {client.limits.excluded} excluded, {client.received / 1e6:.2f} MB downloaded"
        )
    if failed:
        sys.exit("Incomplete events: " + ", ".join(failed))


if __name__ == "__main__":
    try:
        main()
    except RateLimited as error:
        sys.exit(str(error))
