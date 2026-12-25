from unittest.mock import Mock

import pytest

from scripts.archive import context_index, sync_github


def test_discovery(monkeypatch):
    monkeypatch.setenv("GH_TOKEN", "test")
    pages = [Mock(links={"next": {}}), Mock(links={})]
    for page, name in zip(pages, ["second", "first"]):
        page.json.return_value = [{"owner": {"login": "jaca230"}, "name": name}]
    get = Mock(side_effect=pages)
    monkeypatch.setattr(sync_github.requests, "get", get)
    assert sync_github.repositories() == ["first", "second"]
    assert get.call_args.kwargs["params"]["page"] == 2
    pages[0].json.return_value[0]["name"] = "../outside"
    get.side_effect = pages
    with pytest.raises(ValueError):
        sync_github.repositories()


def test_clone_update_and_index(tmp_path):
    git = sync_github.git
    remote = tmp_path / "source"
    remote.mkdir()
    git(remote, "init", "-q", "-b", "main")
    git(remote, "config", "user.name", "Example")
    git(remote, "config", "user.email", "test@example.com")
    (remote / "README.md").write_text("first")
    git(remote, "add", "README.md")
    git(remote, "commit", "-qm", "initial")
    dest = tmp_path / "github" / "manual"
    dest.parent.mkdir()
    assert sync_github.sync_repo(dest, str(remote)) == "cloned"
    assert sync_github.sync_repo(dest, str(remote)) == "current"
    (remote / "README.md").write_text("second")
    git(remote, "commit", "-qam", "next")
    assert sync_github.sync_repo(dest, str(remote)) == "updated"
    assert (dest / "README.md").read_text() == "second"
    (dest / "README.md").write_text("private changes")
    (dest / "private.md").write_text("personal")
    assert sync_github.sync_repo(dest, str(remote)).startswith("skipped")
    assert (dest / "README.md").read_text() == "private changes"
    assert sync_github.sync_repo(dest, "other").startswith("skipped")
    assert list(dict(context_index.github_docs(tmp_path))) == [
        "github/manual/README.md"
    ]
