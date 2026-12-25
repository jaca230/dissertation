from io import BytesIO
from unittest.mock import Mock

import pytest
import requests

from scripts.archive import sync_indico as indico


def test_manifest():
    url = indico.HOST + "/event/15146/attachments/1/3/test.pdf"
    legacy = {"_type": "LocalFile", "id": "3", "fileName": "test.pdf", "url": url}
    file = {
        "_type": "attachment",
        "type": "file",
        "id": 3,
        "filename": "../test.pdf",
        "download_url": url,
        "size": 3,
    }
    data = [legacy, {"sessions": [{"folders": [{"attachments": [file]}]}]}, legacy]
    files = indico.files_for("15146", data)
    assert list(files) == ["3"]
    assert files["3"]["size"] == 3
    assert "/" not in files["3"]["filename"]
    file["download_url"] = "https://example.com/test.pdf"
    with pytest.raises(indico.ArchiveError):
        indico.files_for("15146", data)


def test_download(tmp_path, monkeypatch):
    monkeypatch.setattr(indico.time, "sleep", lambda _: None)
    session = Mock()
    client = indico.Client(session)
    path = tmp_path / "file.pdf"
    info = {
        "url": indico.HOST + "/event/15146/attachments/1/3/test.pdf",
        "size": 3,
        "checksum": "900150983cd24fb0d6963f7d28e17f72",
    }
    for data in (b"abc", b"xyz"):
        response = requests.Response()
        response.status_code = 200
        response.raw = BytesIO(data)
        session.get.return_value = response
        if data == b"abc":
            client.download(path, info)
        else:
            with pytest.raises(indico.ArchiveError):
                client.download(path, info)
        assert session.get.call_args.kwargs["allow_redirects"] is False
        assert path.read_bytes() == b"abc"
        assert not list(tmp_path.glob("*.part"))
    assert client.saved == 1
    assert client.received == 6


def test_restricted_export():
    client = indico.Client(Mock())
    client.read = Mock(return_value=b'{"results":[]}')
    with pytest.raises(indico.ArchiveError, match="INDICO_TOKEN"):
        client.export("17600", "contributions")
