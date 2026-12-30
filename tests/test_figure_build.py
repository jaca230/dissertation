"""Verify that a checkout without generated artwork can recreate the manuscript plots."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def test_make_figures_from_empty_output(tmp_path):
    root = Path(__file__).resolve().parents[1]
    shutil.copy(root / "Makefile", tmp_path)
    shutil.copytree(
        root / "scripts/figures",
        tmp_path / "scripts/figures",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    scans = Path("resources/figures/chapters/01_introduction/history")
    shutil.copytree(root / scans, tmp_path / scans)
    event = Path("resources/figures/chapters/01_introduction/simulation/event141.json")
    (tmp_path / event.parent).mkdir(parents=True)
    shutil.copy(root / event, tmp_path / event)
    subprocess.run(
        ["make", "figures"],
        cwd=tmp_path,
        env={
            **os.environ,
            "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}",
        },
        check=True,
        timeout=90,
    )
    names = {
        match
        for tex in (root / "src").rglob("*.tex")
        for match in re.findall(
            # Match literal paths and the reading copy's \diagram arguments.
            r"(?:\\includegraphics(?:\[[^]]*\])?\{\.\./resources/figures/generated/"
            r"|\\diagram\{)([^#}]+)\}",
            tex.read_text(),
        )
    }
    assert names
    for name in names:
        path = tmp_path / "resources/figures/generated" / name
        if not path.suffix:
            path = path.with_suffix(".pdf")
        assert path.stat().st_size > 0
