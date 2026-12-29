"""Serve only the writing dashboard, its progress and the two local PDFs."""

import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock

from .activity import activity
from .generate import ROOT, dashboard

PROGRESS = "schedule-progress.json"
MAX_BYTES = 2_000_000


def valid_date(value):
    if not isinstance(value, str):
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def valid_state(state):
    if not isinstance(state, dict) or set(state) - {"extra", "journal"} != {
        "version",
        "mode",
        "dates",
        "notes",
        "done",
    }:
        return False
    if state["version"] != 1 or state["mode"] not in ("daily", "weekdays"):
        return False
    for field in ("notes", "done", "dates"):
        if not isinstance(state[field], dict):
            return False
    # Permit older IDs so removing a section does not discard its history.
    for field in ("notes", "done"):
        for key, value in state[field].items():
            if not re.fullmatch(r"(?:review-|appendix-)?\d+(?:\.\d+)*", key):
                return False
            if not isinstance(value, str) or (
                field == "done" and not valid_date(value)
            ):
                return False
    journal = state.get("journal", {})
    if not isinstance(journal, dict):
        return False
    for day, entry in journal.items():
        if (
            not valid_date(day)
            or not isinstance(entry, dict)
            or not isinstance(entry.get("note"), str)
            or not isinstance(entry.get("todos"), list)
        ):
            return False
        for todo in entry["todos"]:
            if (
                not isinstance(todo, dict)
                or not isinstance(todo.get("text"), str)
                or not todo["text"].strip()
                or not isinstance(todo.get("done"), bool)
            ):
                return False
    extra = state.get("extra", {})
    if not isinstance(extra, dict) or not all(
        valid_date(day)
        and isinstance(entries, list)
        and all(isinstance(v, str) for v in entries)
        for day, entries in extra.items()
    ):
        return False
    for pace, config in state["dates"].items():
        if (
            pace not in ("daily", "weekdays")
            or not isinstance(config, dict)
            or set(config) != {"start", "off"}
        ):
            return False
        if (
            not valid_date(config["start"])
            or not "2000-01-01" <= config["start"] <= "2099-12-31"
        ):
            return False
        if not isinstance(config["off"], list) or not all(
            map(valid_date, config["off"])
        ):
            return False
    return True


def revision(content):
    return '"' + hashlib.sha256(content).hexdigest() + '"'


class ScheduleHandler(BaseHTTPRequestHandler):
    def allowed(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return (
            self.headers.get("Host") == host
            and self.headers.get("Origin", "http://" + host) == "http://" + host
        )

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        super().end_headers()

    def reply(self, body, mime, etag=None):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        if etag:
            self.send_header("ETag", etag)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.allowed():
            return self.send_error(403)
        root = self.server.root
        try:
            if self.path == "/":
                html = dashboard(root).replace(
                    'data-storage="browser"', 'data-storage="repo" data-journal="enabled"'
                )
                return self.reply(html.encode(), "text/html; charset=utf-8")
            if self.path.startswith("/activity/"):
                day = self.path.removeprefix("/activity/")
                if not valid_date(day) or not "2000" <= day < "2100":
                    return self.send_error(400)
                try:
                    result = activity(root, date.fromisoformat(day))
                except (OSError, subprocess.SubprocessError, ValueError):
                    return self.send_error(503, "Git activity unavailable")
                return self.reply(json.dumps(result).encode(), "application/json")
            if self.path == "/progress":
                content = (root / PROGRESS).read_bytes()
                if not valid_state(json.loads(content)):
                    raise ValueError
                return self.reply(content, "application/json", revision(content))
            if self.path in ("/main.pdf", "/reading.pdf"):
                with (root / "build" / self.path[1:]).open("rb") as pdf:
                    self.send_response(200)
                    self.send_header("Content-Type", "application/pdf")
                    self.end_headers()
                    return shutil.copyfileobj(pdf, self.wfile)
        except ValueError:
            return self.send_error(
                409, "Check schedule files for invalid data or merge conflicts"
            )
        except OSError:
            return self.send_error(404, "File unavailable")
        self.send_error(404)

    def do_PUT(self):
        if not self.allowed():
            return self.send_error(403)
        if self.path != "/progress":
            return self.send_error(404)
        if self.headers.get_content_type() != "application/json":
            return self.send_error(415)
        path = self.server.root / PROGRESS
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_BYTES:
                return self.send_error(413)
            state = json.loads(self.rfile.read(size))
            if not valid_state(state):
                return self.send_error(400)
            data = (
                json.dumps(state, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
            ).encode()
            if len(data) > MAX_BYTES:
                return self.send_error(413)
            with self.server.save_lock:
                return self.persist(path, data)
        except (ValueError, RecursionError):
            return self.send_error(400)
        except OSError:
            return self.send_error(500, "Unable to save schedule")

    def persist(self, path, data):
        # Protect against stale tabs and changes from a Git pull.
        if self.headers.get("If-Match") != revision(path.read_bytes()):
            return self.send_error(412)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            pending = Path(tmp.name)
            try:
                tmp.write(data)
                tmp.close()
                pending.replace(path)
            finally:
                pending.unlink(missing_ok=True)
        self.reply(b"", "application/json", revision(data))


def server(root=ROOT, port=8765):
    httpd = ThreadingHTTPServer(("127.0.0.1", port), ScheduleHandler)
    httpd.root = root
    httpd.save_lock = Lock()
    return httpd


if __name__ == "__main__":
    with server() as app:
        print(
            f"Open http://127.0.0.1:{app.server_port}/  ·  Ctrl+C to stop", flush=True
        )
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass
