import pathlib
import subprocess

import pytest

from infra import git
from infra.git import Committed, Done, Failed


def sh(cwd: pathlib.Path, *a: str) -> str:
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def repo(folder: pathlib.Path) -> pathlib.Path:
    folder.mkdir(parents=True, exist_ok=True)
    sh(folder, "init", "-q", "-b", "main")
    sh(folder, "config", "user.name", "t")
    sh(folder, "config", "user.email", "t@t")
    sh(folder, "config", "commit.gpgsign", "false")
    return folder


def commit_file(root: pathlib.Path, name: str, text: str = "x") -> Committed:
    (root / name).write_text(text)
    assert git.add(root, (name,)) == Done()
    c = git.commit(root, f"add {name}")
    assert isinstance(c, Committed), c
    return c


def test_a_fresh_repository_has_no_head_and_no_files(tmp_path: pathlib.Path) -> None:
    root = repo(tmp_path / "r")
    h = git.head(root)
    assert isinstance(h, Failed) and h.code != 0 and h.stderr
    assert git.tracked(root) == ()


def test_a_commit_that_works(tmp_path: pathlib.Path) -> None:
    root = repo(tmp_path / "r")
    c = commit_file(root, "a.txt")
    assert c.sha == sh(root, "rev-parse", "HEAD") and git.head(root) == c.sha
    assert sh(root, "log", "-1", "--format=%s") == "add a.txt"


def test_tracked_lists_the_files_git_holds(tmp_path: pathlib.Path) -> None:
    root = repo(tmp_path / "r")
    commit_file(root, "b.txt")
    commit_file(root, "a.txt")
    (root / "untracked.txt").write_text("u")
    assert git.tracked(root) == ("a.txt", "b.txt")


def test_a_commit_with_nothing_staged_is_failed_and_says_why(tmp_path: pathlib.Path) -> None:
    root = repo(tmp_path / "r")
    first = commit_file(root, "a.txt")
    f = git.commit(root, "nothing")
    assert isinstance(f, Failed) and f.code == 1 and "nothing to commit" in (f.stderr + f.stdout)
    assert git.head(root) == first.sha


def test_add_of_a_missing_path_is_failed_with_gits_message(tmp_path: pathlib.Path) -> None:
    root = repo(tmp_path / "r")
    f = git.add(root, ("no-such-file",))
    assert isinstance(f, Failed) and "no-such-file" in f.stderr


def test_a_push_to_a_local_bare_repository_works(tmp_path: pathlib.Path) -> None:
    sh(tmp_path, "init", "-q", "--bare", "-b", "main", "origin.git")
    root = repo(tmp_path / "w")
    sh(root, "remote", "add", "origin", str(tmp_path / "origin.git"))
    c = commit_file(root, "a.txt")
    assert git.push(root, "origin", "main") == Done()
    assert sh(tmp_path / "origin.git", "rev-parse", "main") == c.sha


def test_a_push_refused_because_the_remote_moved_is_failed_with_gits_message(tmp_path: pathlib.Path) -> None:
    origin = tmp_path / "origin.git"
    sh(tmp_path, "init", "-q", "--bare", "-b", "main", "origin.git")
    one, two = repo(tmp_path / "one"), repo(tmp_path / "two")
    for r in (one, two):
        sh(r, "remote", "add", "origin", str(origin))
    commit_file(one, "a.txt")
    commit_file(two, "b.txt")
    assert git.push(one, "origin", "main") == Done()
    moved = sh(origin, "rev-parse", "main")
    f = git.push(two, "origin", "main")
    assert isinstance(f, Failed) and f.code != 0 and "'git pull' before pushing again" in f.stderr      # git's own advice, kept as it said it
    assert sh(origin, "rev-parse", "main") == moved


def test_calls_on_a_folder_that_is_not_a_repository_are_failed(tmp_path: pathlib.Path) -> None:
    plain = tmp_path / "plain"
    plain.mkdir()
    for result in (git.head(plain), git.tracked(plain), git.add(plain, ("x",)), git.commit(plain, "m"), git.push(plain, "origin", "main")):
        assert isinstance(result, Failed) and result.code != 0 and "not a git repository" in result.stderr, result


def test_a_folder_that_does_not_exist_is_failed_not_raised(tmp_path: pathlib.Path) -> None:
    f = git.head(tmp_path / "missing")
    assert isinstance(f, Failed)


def moved_remote(tmp_path: pathlib.Path, same_file: bool) -> tuple[pathlib.Path, pathlib.Path]:
    """A bare origin that another clone has moved ahead of `two`; `two` has a commit of its own."""
    sh(tmp_path, "init", "-q", "--bare", "-b", "main", "origin.git")
    one, two = repo(tmp_path / "one"), repo(tmp_path / "two")
    for r in (one, two):
        sh(r, "remote", "add", "origin", str(tmp_path / "origin.git"))
    commit_file(one, "a.txt", "one")
    assert git.push(one, "origin", "main") == Done()
    sh(two, "pull", "-q", "origin", "main")
    commit_file(one, "c.txt" if not same_file else "a.txt", "from one")
    assert git.push(one, "origin", "main") == Done()
    commit_file(two, "d.txt" if not same_file else "a.txt", "from two")
    return one, two


def test_pull_rebase_puts_our_commit_on_top_of_the_remote_one_and_the_push_then_works(tmp_path: pathlib.Path) -> None:
    _, two = moved_remote(tmp_path, same_file=False)
    assert isinstance(git.push(two, "origin", "main"), Failed)
    assert git.pull_rebase(two, "origin") == Done()
    assert git.push(two, "origin", "main") == Done()
    assert sh(two, "log", "--format=%s", "-3") == "add d.txt\nadd c.txt\nadd a.txt"
    assert sh(tmp_path / "origin.git", "rev-parse", "main") == sh(two, "rev-parse", "HEAD")


def test_pull_rebase_with_a_conflict_is_failed_and_leaves_the_repository_as_it_was(tmp_path: pathlib.Path) -> None:
    _, two = moved_remote(tmp_path, same_file=True)
    before = sh(two, "rev-parse", "HEAD")
    f = git.pull_rebase(two, "origin")
    assert isinstance(f, Failed) and f.code != 0
    assert sh(two, "rev-parse", "HEAD") == before and sh(two, "status", "--porcelain") == ""
    assert not (two / ".git" / "rebase-merge").exists()


def test_pull_rebase_with_a_file_changed_but_not_staged_still_works(tmp_path: pathlib.Path) -> None:
    _, two = moved_remote(tmp_path, same_file=False)
    (two / "d.txt").write_text("edited after the commit")
    assert git.pull_rebase(two, "origin") == Done()
    assert (two / "d.txt").read_text() == "edited after the commit"


def test_pull_rebase_from_a_remote_that_does_not_exist_is_failed(tmp_path: pathlib.Path) -> None:
    root = repo(tmp_path / "r")
    commit_file(root, "a.txt")
    assert isinstance(git.pull_rebase(root, str(tmp_path / "nowhere.git")), Failed)


def test_short_head_is_a_prefix_of_the_full_hash(tmp_path: pathlib.Path) -> None:
    root = repo(tmp_path / "r")
    c = commit_file(root, "a.txt")
    short = git.head(root, short=True)
    assert isinstance(short, str) and 4 <= len(short) < len(c.sha) and c.sha.startswith(short)


def test_dirty_sees_new_modified_and_staged_files_under_a_path_and_nothing_else(tmp_path: pathlib.Path) -> None:
    root = repo(tmp_path / "r")
    (root / "run").mkdir()
    commit_file(root, "run/a.txt")
    commit_file(root, "other.txt")
    assert git.dirty(root, "run") is False
    (root / "other.txt").write_text("changed")
    assert git.dirty(root, "run") is False
    (root / "run" / "a.txt").write_text("changed")
    assert git.dirty(root, "run") is True
    assert git.add(root, ("run",)) == Done() and git.dirty(root, "run") is True      # staged, not committed
    assert isinstance(git.commit(root, "c"), Committed) and git.dirty(root, "run") is False
    (root / "run" / "new.txt").write_text("n")
    assert git.dirty(root, "run") is True


def test_dirty_in_a_folder_that_is_not_a_repository_is_failed(tmp_path: pathlib.Path) -> None:
    assert isinstance(git.dirty(tmp_path, "x"), Failed)


def test_a_missing_git_program_is_a_failure_and_not_an_exception(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))      # a folder with no git in it
    result = git.call(tmp_path, "status")
    assert isinstance(result, Failed) and result.code == -1 and result.stderr


def test_pull_rebase_outside_a_repository_is_a_failure(tmp_path: pathlib.Path) -> None:
    assert isinstance(git.pull_rebase(tmp_path, "origin"), Failed)
