import pathlib
import subprocess
from unittest.mock import create_autospec

import pytest

from core import repo
from core.tree import FileText, Tree
from infra import git

from conftest import make_repo


def refused(why: str) -> git.Failed:
    return git.Failed(code=1, stderr=why)


def test_nothing_of_repo_is_offered_to_an_operation() -> None:
    assert repo.__all__ == []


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
    t = repo.read(tmp_path)
    assert [f.path for f in t.files] == ["a.txt", "d/b.py", "limit"]
    assert t.text("d/b.py") == "b\n" and t.text("bin") is None and t.text("untracked") is None


def test_read_when_git_cannot_list_the_files_raises_because_the_run_cannot_go_on(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(git, "tracked", create_autospec(git.tracked, return_value=refused("not a git repository")))
    with pytest.raises(RuntimeError, match="not a git repository"):
        repo.read(tmp_path)


def test_the_tree_shapes_are_the_ones_legacy_uses() -> None:
    from legacy import tree
    assert tree.Tree is Tree and tree.FileText is FileText
    t = Tree(files=(FileText(path="a", text="1"),))
    assert t.with_files((FileText(path="a", text="2"), FileText(path="b", text="3"))).text("a") == "2"


def test_head_is_the_short_hash_asked_of_git(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    s = create_autospec(git.head, return_value="abc1234")
    monkeypatch.setattr(git, "head", s)
    assert repo.head(tmp_path) == "abc1234"
    s.assert_called_once_with(tmp_path, short=True)


def test_head_when_git_cannot_name_a_commit_raises_because_the_run_cannot_go_on(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(git, "head", create_autospec(git.head, return_value=refused("unknown revision HEAD")))
    with pytest.raises(RuntimeError, match="unknown revision"):
        repo.head(tmp_path)


def test_write_writes_and_removes_files_and_touches_no_other(tmp_path: pathlib.Path) -> None:
    (tmp_path / "old.txt").write_text("old")
    (tmp_path / "keep.txt").write_text("keep")
    repo.write(tmp_path, (FileText(path="new/n.txt", text="n"), FileText(path="old.txt", text=""), FileText(path="never-was.txt", text="")))
    assert (tmp_path / "new" / "n.txt").read_text() == "n" and not (tmp_path / "old.txt").exists() and (tmp_path / "keep.txt").read_text() == "keep"


def test_put_back_restores_what_git_tracks_and_removes_what_the_change_made(tmp_path: pathlib.Path) -> None:
    make_repo(tmp_path, {"a.txt": "a\n", "b.txt": "b\n"})
    repo.write(tmp_path, (FileText(path="a.txt", text="changed\n"), FileText(path="b.txt", text=""), FileText(path="new.txt", text="n\n")))
    subprocess.run(["git", "add", "--", "a.txt", "b.txt", "new.txt"], cwd=tmp_path, check=True)
    assert git.unstage(tmp_path, ("a.txt", "b.txt", "new.txt")) == git.Done()
    assert repo.put_back(tmp_path, ("a.txt", "b.txt", "new.txt")) is None
    assert (tmp_path / "a.txt").read_text() == "a\n" and (tmp_path / "b.txt").read_text() == "b\n" and not (tmp_path / "new.txt").exists()
    assert subprocess.run(["git", "status", "--porcelain"], cwd=tmp_path, capture_output=True, text=True).stdout == ""


def test_put_back_of_only_new_files_restores_nothing(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    make_repo(tmp_path)
    (tmp_path / "new.txt").write_text("n")
    restore = create_autospec(git.restore)
    monkeypatch.setattr(git, "restore", restore)
    assert repo.put_back(tmp_path, ("new.txt",)) is None and not (tmp_path / "new.txt").exists()
    restore.assert_not_called()


def test_put_back_says_what_git_refused(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    make_repo(tmp_path)
    monkeypatch.setattr(git, "restore", create_autospec(git.restore, return_value=refused("locked")))
    assert repo.put_back(tmp_path, ("README.md",)) == "git could not restore README.md: locked"
    monkeypatch.setattr(git, "tracked", create_autospec(git.tracked, return_value=refused("no index")))
    assert repo.put_back(tmp_path, ("README.md",)) == "git could not list the files: no index"
