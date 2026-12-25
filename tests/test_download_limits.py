from unittest.mock import MagicMock

import pytest

from scripts.archive import sync_elogs, sync_indico, sync_pioneerdoc
from scripts.archive.download_limits import Excluded, Limits


def test_limits():
    limits = Limits()
    limits.check("slides.pdf", 256_000_000)
    with pytest.raises(Excluded):
        limits.check("slides.pdf", 256_000_001)
    with pytest.raises(Excluded):
        limits.check("Meeting.Mp4")
    with pytest.raises(Excluded):
        Limits(include_mp4=True).check("meeting.mp4", 256_000_001)
    Limits(0, True).check("recording.mp4", 500_000_000)


def test_no_request_for_known_exclusions(tmp_path):
    session = MagicMock()
    with pytest.raises(Excluded):
        sync_elogs.Client(session).download("meeting", tmp_path / "meeting.MP4")
    with pytest.raises(Excluded):
        sync_indico.Client(session).download(
            tmp_path / "data.bin", {"size": 300_000_000}
        )
    assert not session.mock_calls


@pytest.mark.parametrize(
    "headers",
    [
        {"Content-Disposition": 'attachment; filename="meeting.MP4"'},
        {"Content-Type": "video/mp4; codecs=avc1"},
        {"Content-Length": "256000001"},
    ],
)
def test_doc_skips_before_stream(tmp_path, headers):
    client = sync_pioneerdoc.Client(MagicMock())
    response = client.session.request.return_value
    response.status_code = 200
    response.__enter__.return_value = response
    response.headers = headers
    with pytest.raises(Excluded):
        sync_pioneerdoc.download(
            client, sync_pioneerdoc.BASE + "documents/1/files/2", tmp_path
        )
    response.iter_content.assert_not_called()
    assert not list(tmp_path.iterdir())


def test_unknown_size_preserves_previous_file(tmp_path):
    client = sync_indico.Client(MagicMock(), Limits(1))
    response = client.session.get.return_value
    response.status_code = 200
    response.__enter__.return_value = response
    response.headers = {}
    response.iter_content.return_value = [b"x" * 1_000_000, b"y"]
    target = tmp_path / "notes.pdf"
    target.write_bytes(b"original")
    with pytest.raises(Excluded):
        client.download(target, {"size": None, "url": sync_indico.HOST + "/file"})
    assert target.read_bytes() == b"original"
    assert list(tmp_path.iterdir()) == [target]
