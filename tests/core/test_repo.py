import pathlib
from unittest.mock import create_autospec

import pytest

from core import execution, repo
from core.repo import Failed, FileText, Published, Tree
from infra import git

import captured


def started(tmp_path: pathlib.Path, push_to: str | None = None) -> execution.Execution:
    return execution.start("op", str(tmp_path), "runs", push_to=push_to)


def stub(monkeypatch: pytest.MonkeyPatch, name: str, *results: object) -> object:
    s = create_autospec(getattr(git, name), side_effect=list(results) if len(results) > 1 else None, return_value=results[0])
    monkeypatch.setattr(git, name, s)
    return s


def land(monkeypatch: pytest.MonkeyPatch, **given: object) -> dict[str, object]:
    """git stand-ins that succeed unless a test says otherwise (a tuple is the successive results)."""
    defaults: dict[str, object] = {"add": git.Done(), "commit": git.Committed(sha="c1"), "push": git.Done(), "pull_rebase": git.Done(), "head": "c2"}
    out = {}
    for name, d in defaults.items():
        r = given.get(name, d)
        out[name] = stub(monkeypatch, name, *(r if isinstance(r, tuple) else (r,)))
    return out


def refused(why: str) -> git.Failed:
    return git.Failed(code=1, stderr=why)


# ---- read ----------------------------------------------------------------------------------------------------

def test_read_gives_the_tracked_text_files_and_leaves_out_missing_non_text_and_oversized(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "a.txt").write_text("a")
    (tmp_path / "d").mkdir()
    (tmp_path / "d" / "b.py").write_text("b\n")
    (tmp_path / "bin").write_bytes(b"\xff\xfe")
    (tmp_path / "big").write_text("x" * 2_000_001)
    (tmp_path / "limit").write_text("y" * 2_000_000)
    (tmp_path / "untracked").write_text("u")
    (tmp_path / "sub").mkdir()      # a submodule shows up in the list as a folder
    monkeypatch.setattr(git, "tracked", create_autospec(git.tracked, return_value=("a.txt", "bin", "big", "d/b.py", "gone", "limit", "sub")))
    started(tmp_path)
    t = repo.read()
    assert [f.path for f in t.files] == ["a.txt", "d/b.py", "limit"]
    assert t.text("d/b.py") == "b\n" and t.text("bin") is None and t.text("untracked") is None


def test_read_when_git_cannot_list_the_files_raises_because_the_run_cannot_go_on(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(git, "tracked", create_autospec(git.tracked, return_value=refused("not a git repository")))
    started(tmp_path)
    with pytest.raises(RuntimeError, match="not a git repository"):
        repo.read()


def test_the_tree_shapes_are_the_ones_legacy_uses() -> None:
    from legacy import tree
    assert tree.Tree is Tree and tree.FileText is FileText
    t = Tree(files=(FileText(path="a", text="1"),))
    assert t.with_files((FileText(path="a", text="2"), FileText(path="b", text="3"))).text("a") == "2"


# ---- publish -------------------------------------------------------------------------------------------------

def test_publish_writes_and_removes_files_adds_those_paths_and_the_record_folder_and_commits(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "old.txt").write_text("old")
    (tmp_path / "keep.txt").write_text("keep")
    g = land(monkeypatch)
    ex = started(tmp_path)
    result = repo.publish((FileText(path="new/n.txt", text="n"), FileText(path="old.txt", text="")), "feat: a thing")
    assert result == Published(sha="c1", pushed=False)
    assert (tmp_path / "new" / "n.txt").read_text() == "n" and not (tmp_path / "old.txt").exists() and (tmp_path / "keep.txt").read_text() == "keep"
    g["add"].assert_called_once_with(tmp_path, ("new/n.txt", "old.txt", ex.folder))  # type: ignore[attr-defined]
    g["commit"].assert_called_once_with(tmp_path, "feat: a thing")  # type: ignore[attr-defined]
    last = execution.entries()[-1]
    assert isinstance(last, execution.PublishedEntry) and last.paths == ("new/n.txt", "old.txt")
    assert "published" in (tmp_path / ex.folder / "record.jsonl").read_text()      # on disk before the commit was made


def test_publish_without_push_to_pushes_nothing(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    g = land(monkeypatch)
    started(tmp_path)
    assert repo.publish((FileText(path="a", text="a"),), "feat: a") == Published(sha="c1", pushed=False)
    g["push"].assert_not_called()  # type: ignore[attr-defined]
    g["pull_rebase"].assert_not_called()  # type: ignore[attr-defined]


def test_publish_with_push_to_pushes_head_there(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    g = land(monkeypatch)
    started(tmp_path, push_to="origin")
    assert repo.publish((FileText(path="a", text="a"),), "feat: a") == Published(sha="c1", pushed=True)
    g["push"].assert_called_once_with(tmp_path, "origin", "HEAD")  # type: ignore[attr-defined]
    g["pull_rebase"].assert_not_called()  # type: ignore[attr-defined]


def test_a_push_refused_once_is_rebased_and_pushed_again_and_the_sha_is_the_rebased_one(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    g = land(monkeypatch, push=(refused("fetch first"), git.Done()))
    started(tmp_path, push_to="origin")
    assert repo.publish((FileText(path="a", text="a"),), "feat: a") == Published(sha="c2", pushed=True)
    g["pull_rebase"].assert_called_once_with(tmp_path, "origin")  # type: ignore[attr-defined]
    assert g["push"].call_count == 2  # type: ignore[attr-defined]


def test_a_push_refused_twice_is_failed_with_the_last_reason(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    g = land(monkeypatch, push=(refused("first"), refused("second")))
    started(tmp_path, push_to="origin")
    result = repo.publish((FileText(path="a", text="a"),), "feat: a")
    assert isinstance(result, Failed) and "second" in result.reason
    assert g["push"].call_count == 2 and g["pull_rebase"].call_count == 1  # type: ignore[attr-defined]
    assert isinstance(execution.entries()[-1], execution.FailedEntry)


def test_a_rebase_that_fails_is_failed_and_pushes_no_more(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    g = land(monkeypatch, push=refused("fetch first"), pull_rebase=refused("conflict in a"))
    started(tmp_path, push_to="origin")
    result = repo.publish((FileText(path="a", text="a"),), "feat: a")
    assert isinstance(result, Failed) and "conflict in a" in result.reason
    assert g["push"].call_count == 1  # type: ignore[attr-defined]


def test_a_commit_refused_is_failed_and_noted_and_nothing_is_pushed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    g = land(monkeypatch, commit=git.Failed(code=1, stderr="hook said no", stdout=""))
    started(tmp_path, push_to="origin")
    result = repo.publish((FileText(path="a", text="a"),), "feat: a")
    assert isinstance(result, Failed) and "hook said no" in result.reason
    last = execution.entries()[-1]
    assert isinstance(last, execution.FailedEntry) and "hook said no" in last.reason
    g["push"].assert_not_called()  # type: ignore[attr-defined]


def test_an_add_refused_is_failed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    g = land(monkeypatch, add=refused("pathspec"))
    started(tmp_path)
    assert isinstance(repo.publish((FileText(path="a", text="a"),), "feat: a"), Failed)
    g["commit"].assert_not_called()  # type: ignore[attr-defined]


# ---- head ----------------------------------------------------------------------------------------------------

def test_head_is_the_short_hash_asked_of_git(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    s = stub(monkeypatch, "head", "abc1234")
    started(tmp_path)
    assert repo.head() == "abc1234"
    s.assert_called_once_with(tmp_path, short=True)  # type: ignore[attr-defined]


def test_head_when_git_cannot_name_a_commit_raises_because_the_run_cannot_go_on(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub(monkeypatch, "head", refused("unknown revision HEAD"))
    started(tmp_path)
    with pytest.raises(RuntimeError, match="unknown revision"):
        repo.head()
