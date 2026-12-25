import json
import sqlite3
from zipfile import ZipFile

from scripts.archive import context_index as index


def test_update(tmp_path, monkeypatch):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    path = tmp_path / "elogs" / "Beam+team" / "3" / "entry.json"
    path.parent.mkdir(parents=True)
    path.write_text(
        json.dumps(
            {
                "url": "https://example.org/3",
                "fields": {"Subject": "LGAD"},
                "header": "Jan 2026",
                "text": "timing resolution",
            }
        )
    )
    doc = tmp_path / "pioneerdoc" / "22" / "test.txt"
    doc.parent.mkdir(parents=True)
    doc.write_text("Timing and energy resolution")
    index.build(db, tmp_path)
    assert len(list(index.search(db, "timing resolution"))) == 2
    assert len(list(index.search(db, "timing resolution", phrase=True))) == 1
    assert (
        next(index.search(db, "LGAD timing", "elogs"))["url"] == "https://example.org/3"
    )
    with monkeypatch.context() as m:
        m.setattr(index, "extract", lambda _: (_ for _ in ()).throw(AssertionError()))
        index.build(db, tmp_path)
    path.unlink()
    doc.write_text("Beamline")
    index.build(db, tmp_path)
    assert not list(index.search(db, "timing"))
    assert next(index.search(db, "beamline"))["source"] == "pioneerdoc"


def test_slide_order(tmp_path):
    deck = tmp_path / "test.pptx"
    with ZipFile(deck, "w") as z:
        z.writestr(
            "ppt/presentation.xml",
            """<root xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
        <sldIdLst><sldId r:id="b"/><sldId r:id="a"/></sldIdLst>
        <sections><sldId id="123"/></sections></root>""",
        )
        z.writestr(
            "ppt/_rels/presentation.xml.rels",
            '<root><rel Id="a" Target="slides/slide1.xml"/><rel Id="b" Target="slides/slide2.xml"/></root>',
        )
        for i in (1, 2):
            z.writestr(f"ppt/slides/slide{i}.xml", f"<slide><t>content {i}</t></slide>")
    assert list(index.slides(deck)) == [
        ("slide 1", "content 2"),
        ("slide 2", "content 1"),
    ]


def test_ocr_only_on_sparse_pages(monkeypatch):
    calls = []

    def recognize(path, number):
        calls.append(number)
        return {2: "Scanned ATAR detector design", 3: ""}[number]

    monkeypatch.setattr(index, "ocr_page", recognize)
    text = b"Native text with enough information\f12\f\f"
    assert list(index.pdf_pages("example.pdf", text)) == [
        ("page 1", "Native text with enough information"),
        ("page 2 (OCR)", "12 Scanned ATAR detector design"),
    ]
    assert calls == [2, 3]


def test_semantic_update_and_pruning(tmp_path, monkeypatch):
    import numpy as np

    class Encoder:
        def chunks(self, title, body):
            yield 0, [int("energy" in body)]

        def encode(self, batch):
            return np.eye(384, dtype=np.float32)[[t[0] for t in batch]]

    emb = index.local_embeddings
    monkeypatch.setattr(emb, "Encoder", Encoder)
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    doc = tmp_path / "indico" / "title.txt"
    doc.parent.mkdir()
    doc.write_text("energy")
    index.build(db, tmp_path)
    emb.build_vectors(db)
    assert db.execute("select count(*) from vectors").fetchone()[0] == 1
    doc.write_text("different terms")
    index.build(db, tmp_path)
    assert db.execute("select count(*) from vectors").fetchone()[0] == 0
    emb.build_vectors(db)
    doc.unlink()
    index.build(db, tmp_path)
    assert db.execute("select count(*) from vectors").fetchone()[0] == 0


def test_local_model(tmp_path):
    import pytest

    emb = index.local_embeddings
    if not emb.ready():
        pytest.skip("Model not installed")
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    for source, txt in [
        (
            "indico",
            "The scintillator light yield is measured as photoelectrons per MeV.",
        ),
        ("elogs", "The beam line vacuum pressure is stable."),
    ]:
        folder = tmp_path / source
        folder.mkdir()
        (folder / "notes.txt").write_text(txt)
    index.build(db, tmp_path)
    emb.build_vectors(db)
    query = "How many photons are produced per unit of deposited energy?"
    assert not list(index.search(db, query))
    assert next(emb.nearest(db, query, None, 1))["source"] == "indico"
    assert next(emb.nearest(db, query, "elogs", 1))["source"] == "elogs"
    assert (
        index.ranked(db, "scintillator", None, 1, "hybrid", False)[0]["source"]
        == "indico"
    )
