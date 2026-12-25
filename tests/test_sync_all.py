import shutil
import sqlite3
import subprocess
import sys
from unittest.mock import Mock

import pytest

from scripts.archive import sync_all, sync_elogs, sync_indico
from scripts.archive.download_limits import RateLimited


def test_combined_sync(tmp_path):
    # Exercise the real launcher and indexer with offline substitutes for the sites.
    scripts = tmp_path / "scripts" / "archive"
    scripts.mkdir(parents=True)
    for name in (
        "sync_all.py",
        "download_limits.py",
        "context_index.py",
        "local_embeddings.py",
    ):
        shutil.copy(sync_all.ROOT / "scripts" / "archive" / name, scripts)
    for source in ("indico", "elogs", "pioneerdoc", "github"):
        (scripts / f"sync_{source}.py").write_text("""
import os, sys, time
from pathlib import Path
from download_limits import REQUEST_INTERVAL
source = Path(__file__).stem[5:]
assert REQUEST_INTERVAL == 1.0
assert sys.argv[1:] == ([] if source == "github" else ["--max-file-mb", "256"])
folder = Path(".context") / source
folder.mkdir()
if source == "github":
    assert Path(".context/indico/done.txt").exists()
elif source == "pioneerdoc":
    assert Path(".context/elogs/done.txt").exists()
else:
    other = "elogs" if source == "indico" else "indico"
    for _ in range(200):
        if (folder.parent / other).exists():
            break
        time.sleep(0.01)
    else:
        sys.exit(2)
(folder / "done.txt").write_text("archive " + source)
sys.exit(1 if source == "elogs" else 0)
""")
    result = subprocess.run(
        [sys.executable, scripts / "sync_all.py"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
        timeout=15,
    )
    assert result.returncode == 1
    assert result.stderr.strip() == "Incomplete steps: elogs"
    with sqlite3.connect(tmp_path / ".context/.index/archive.sqlite") as db:
        assert db.execute("SELECT count(*) FROM passages").fetchone()[0] == 3


@pytest.mark.parametrize("source", ["indico", "elogs"])
def test_rate_limit(source):
    session = Mock()
    session.get.return_value.status_code = 429
    session.request.return_value.status_code = 429
    with pytest.raises(RateLimited):
        if source == "indico":
            sync_indico.Client(session).get(sync_indico.HOST + "/export/")
        else:
            sync_elogs.Client(session).request(sync_elogs.BASE)
    assert len(session.method_calls) == 1
