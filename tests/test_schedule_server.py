import json
import shutil
from http.client import HTTPConnection
from threading import Thread

import pytest

from scripts.schedule.serve import PROGRESS, ROOT, server


@pytest.fixture
def editor(tmp_path):
    shutil.copy(ROOT / "SCHEDULE.md", tmp_path)
    state = {"version": 1, "mode": "daily", "notes": {}, "dates": {}, "done": {}}
    (tmp_path / PROGRESS).write_text(json.dumps(state))
    with server(tmp_path, 0) as httpd:
        thread = Thread(target=httpd.serve_forever, daemon=True)
        thread.start()

        def request(method="GET", path="/progress", data=None, **headers):
            connection = HTTPConnection(*httpd.server_address, timeout=3)
            try:
                connection.request(
                    method,
                    path,
                    json.dumps(data) if data else None,
                    {"Content-Type": "application/json", **headers},
                )
                response = connection.getresponse()
                return response.status, response.getheader("ETag"), response.read()
            finally:
                connection.close()

        try:
            yield request
        finally:
            httpd.shutdown()
            thread.join()


def test_save_and_stale_tab(editor, tmp_path):
    assert b'data-storage="repo"' in editor(path="/")[2]
    status, tag, content = editor()
    assert status == 200
    state = json.loads(content)
    state["done"]["1.1.4"] = "2026-12-28"
    state["extra"] = {"2026-12-28": ["Appendix F"]}
    state["notes"]["1.1.4"] = "Check π decay plots"
    state["dates"]["daily"] = {"start": "2026-12-27", "off": ["2027-01-01"]}
    status, updated, _ = editor("PUT", data=state, **{"If-Match": tag})
    assert status == 200 and updated != tag
    assert json.loads((tmp_path / PROGRESS).read_text()) == state
    assert editor("PUT", data=json.loads(content), **{"If-Match": tag})[0] == 412
    assert json.loads(editor()[2]) == state
    (tmp_path / PROGRESS).write_bytes(content)
    assert editor("PUT", data=state, **{"If-Match": updated})[0] == 412


def test_reject_invalid_edits(editor):
    _, tag, content = editor()
    state = json.loads(content)
    headers = {"If-Match": tag}
    assert editor("PUT", data=state, Origin="https://example.org", **headers)[0] == 403
    assert editor(path="/.env")[0] == 404
    assert editor("PUT", path="/SCHEDULE.md", data=state, **headers)[0] == 404
    state["done"]["2.1"] = "2027-02-30"
    assert editor("PUT", data=state, **headers)[0] == 400
    assert editor()[2] == content


def test_activity_by_date(editor, tmp_path):
    import os
    import subprocess
    from datetime import datetime

    def git(*args):
        stamp = "2025-02-03T12:00:00"
        subprocess.run(
            ["git", "-C", tmp_path, *args],
            env=dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp),
            check=True,
        )

    git("init", "-q")
    chapter = tmp_path / "src/chapters/01_intro"
    chapter.mkdir(parents=True)
    (chapter / "main.tex").write_text(
        "\\section{Intro}\n\\input{chapters/01_intro/history}\n"
    )
    history = chapter / "history.tex"
    history.write_text(
        "\\subsection{Setup}\nPrivate text\n\\subsection{Results}\n\\includegraphics{resources/figures/generated/result.pdf}\n"
    )
    git("add", "src")
    git(
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.org",
        "commit",
        "-qm",
        "initial",
    )
    history.write_text(history.read_text().replace("Private text", "New private text"))
    fig = tmp_path / "resources/figures/generated/result.pdf"
    fig.parent.mkdir(parents=True)
    fig.write_bytes(b"example")
    for day, path in [(4, history), (5, fig)]:
        stamp = datetime(2025, 2, day, 12).timestamp()
        os.utime(path, (stamp, stamp))
    original = editor()[2]
    for day, expected in [
        (3, ["1.1", "1.1.1", "1.1.2"]),
        (4, ["1.1.1"]),
        (5, ["1.1.2"]),
        (6, []),
    ]:
        status, _, body = editor(path=f"/activity/2025-02-{day:02d}")
        assert status == 200
        assert b"private text" not in body.lower()
        assert [row["section"] for row in json.loads(body)] == expected
    assert editor(path="/activity/2025-02-30")[0] == 400
    assert editor()[2] == original


def test_daily_notes(editor):
    _, tag, content = editor()
    state = json.loads(content)
    todo = {"text": "Verify the pion mass", "done": False}
    state["journal"] = {
        "2026-12-31": {"note": "Worked on π decay", "todos": []},
        "2027-01-01": {"note": "", "todos": [todo]},
    }
    status, tag, _ = editor("PUT", data=state, **{"If-Match": tag})
    assert status == 200
    assert json.loads(editor()[2]) == state
    todo["done"] = "false"
    assert editor("PUT", data=state, **{"If-Match": tag})[0] == 400
    todo["done"] = True
    state["journal"]["bad date"] = state["journal"]["2026-12-31"]
    assert editor("PUT", data=state, **{"If-Match": tag})[0] == 400
