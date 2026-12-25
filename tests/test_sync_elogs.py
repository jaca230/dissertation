import json
from unittest.mock import Mock

import pytest
from bs4 import BeautifulSoup

from scripts.archive import sync_elogs as elog


def page(html):
    return BeautifulSoup(html, "html.parser")


def test_login(monkeypatch):
    monkeypatch.setattr(elog, "credentials", lambda: ("user", "secret"))
    login = page('<input name="upassword">')
    client = elog.Client(Mock())
    client.page = Mock(side_effect=[login, login])
    client.request = Mock(return_value=Mock(__enter__=Mock(), __exit__=Mock()))
    with pytest.raises(elog.LoginError):
        client.summary(elog.BASE + "DAQ/")
    url, fields = client.request.call_args.args
    assert url == elog.BASE + "DAQ/"
    assert fields["upassword"] == (None, "secret")


def entry(number, href="251001_120000/plot.pdf"):
    return page(f"""
    <table><tr><td class="attribhead">Message ID: <b>{number}</b></td></tr>
    <tr><td class="messageframe"><p>Run notes</p></td></tr>
    <tr><td class="attribname">Attachment 1:</td>
    <td class="attribvalue"><a href="{href}">plot.pdf</a></td></tr></table>
    """)


def test_sync(tmp_path, monkeypatch):
    monkeypatch.setattr(elog, "DEST", tmp_path)
    client = elog.Client(Mock())
    client.summary = Mock(
        return_value=page('<td class="list1"><a href="../DAQ/4">4</a></td>')
    )
    second = page('<td class="list2"><a href="9">9</a></td>')
    client.page = Mock(
        side_effect=[second, entry(4), entry(9), second, second, entry(9)]
    )
    client.download = Mock(side_effect=lambda url, path: path.write_bytes(b"data"))
    elog.sync_book(client, "DAQ", 2, False)
    assert client.download.call_count == 2
    assert (
        json.loads((tmp_path / "DAQ/4/entry.json").read_text())["text"] == "Run notes"
    )
    elog.sync_book(client, "DAQ", 2, False)
    assert client.download.call_count == 2
    (tmp_path / "DAQ/9/attachments/251001_120000_plot.pdf").unlink()
    elog.sync_book(client, "DAQ", 2, False)
    assert client.download.call_count == 3


def test_reject_unexpected_pages():
    url = elog.BASE + "DAQ/4"
    for invalid in (
        entry(3),
        entry(4, "https://example.org/251001_120000/file"),
        page('<input name="upassword">'),
    ):
        with pytest.raises(elog.SyncError):
            elog.parse_entry(invalid, url)


def test_progress_and_session(tmp_path, monkeypatch, capsys):
    from io import BytesIO

    def response(body):
        result = elog.requests.Response()
        result.status_code = 200
        result.raw = BytesIO(body)
        result.headers["Content-Length"] = str(len(body))
        return result

    monkeypatch.setattr(elog, "credentials", lambda: ("user", "secret"))
    monkeypatch.setattr(elog.time, "sleep", lambda _: None)
    monkeypatch.setattr(elog.sys.stderr, "isatty", lambda: True)
    session = Mock()
    login = b'<input name="upassword">'
    data = b"x" * 200000
    bodies = [login, b"ok", b"summary", b"summary", data]
    session.request.side_effect = [response(body) for body in bodies]
    client = elog.Client(session)
    with elog.progress(["DAQ", "Trigger"], desc="Logbooks") as books:
        for book in books:
            client.summary(elog.BASE + book + "/")
        client.download(elog.BASE + "DAQ/251001_120000/plot.pdf", tmp_path / "plot.pdf")
    assert (tmp_path / "plot.pdf").read_bytes() == data
    assert client.downloaded == sum(map(len, bodies))
    assert client.attachments == 1
    assert client.requests == 5
    assert client.logins == 1
    assert [call.args[0] for call in session.request.call_args_list] == [
        "GET",
        "POST",
        "GET",
        "GET",
        "GET",
    ]
    output = capsys.readouterr().err
    assert "plot.pdf" in output and "Logbooks" in output and "secret" not in output
