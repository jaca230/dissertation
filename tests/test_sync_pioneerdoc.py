from unittest.mock import Mock

import pytest
from bs4 import BeautifulSoup

from scripts.archive import sync_pioneerdoc as doc


def page(text):
    return BeautifulSoup(text, "html.parser")


def test_catalog():
    client = Mock()
    client.page.side_effect = [
        page(f"""<tr onclick="window.location='{doc.CATALOG}/8'"><td>8</td></tr>
        Showing 1 of 2 results <a href="?page=2">Next</a>"""),
        page(
            f'<tr><td><a href="{doc.CATALOG}/2">2</a></td></tr> Showing 2 of 2 results'
        ),
    ]
    assert doc.catalog(client) == {"8": ["8"], "2": ["2"]}


def test_document():
    url = doc.CATALOG + "/2"
    detail = page(f"""<main><div class="card">Doc #2
        <a href="{url}/revise">Revise</a>
        <a href="{url}/files/50">Download</a>
        <a href="{url}/files/50/view">Preview</a>
        <a href="https://example.org/file.pdf">Web</a></div></main>""")
    record = doc.document(detail, "2")
    assert record["files"] == {url + "/files/50": {}}
    assert record["links"] == ["https://example.org/file.pdf"]
    with pytest.raises(doc.ArchiveError):
        doc.document(detail, "3")


def test_reject_foreign_login():
    session = Mock()
    with pytest.raises(doc.ArchiveError):
        doc.Client(session).request("https://example.org/login", {"email": "user"})
    session.request.assert_not_called()
