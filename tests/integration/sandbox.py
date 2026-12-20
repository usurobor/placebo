"""An operation, the real core and the real state machine, real git and real files in a temporary folder; only the `claude` command is scripted.

An operation that works through `core` alone cannot tell this from a real run: it is given the files it is handed, asks a model that answers as scripted, and returns its change.
What a test learns is what core committed and what the model was asked."""
import json
import os
import pathlib
import stat
import subprocess
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

import pytest

from core import execution, start

from repos import CAPTURES, sh

SCRIPT = """#!/bin/sh
d="{seen}"
n=$(($(cat "$d/n" 2>/dev/null || echo 0) + 1))
echo $n > "$d/n"
for a in "$@"; do printf '%s\\0' "$a"; done > "$d/argv-$n"
pwd > "$d/cwd-$n"
cat "$d/reply-$n.json"
"""


@dataclass(frozen=True)
class Call:
    """One call of the `claude` command: what it was given and where it ran."""
    argv: tuple[str, ...]
    cwd: str


@dataclass(frozen=True)
class Committed:
    """One commit the machine made: its whole message, the new text of each file it added or changed, and the paths it removed."""
    message: str
    files: Mapping[str, str]
    removed: tuple[str, ...] = ()


@dataclass(frozen=True)
class Sandboxed:
    outcomes: tuple[start.Outcome, ...]      # one for each request answered, in order
    commits: tuple[Committed, ...]      # the commits the machine made, oldest first
    calls: tuple[Call, ...]      # the calls of the `claude` command, in order
    root: pathlib.Path      # the repository

    @property
    def outcome(self) -> start.Outcome:
        """The only outcome, for a sandbox that answered one request."""
        [only] = self.outcomes
        return only


def install_claude(tmp_path: pathlib.Path, replies: Sequence[str]) -> pathlib.Path:
    """A folder with a `claude` that answers its n-th call with the n-th reply, each put in the `answered` capture, and notes what it was given. Returns the folder: put it first on PATH."""
    printed = json.loads((CAPTURES / "answered.stdout").read_text())
    bin_ = tmp_path / "bin"
    seen = bin_ / "seen"
    seen.mkdir(parents=True)
    for n, reply in enumerate(replies, 1):
        (seen / f"reply-{n}.json").write_text(json.dumps({**printed, "result": reply}))
    fake = bin_ / "claude"
    fake.write_text(SCRIPT.format(seen=seen))
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    return bin_


def script_claude(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, replies: Sequence[str]) -> pathlib.Path:
    """`install_claude`, and the folder put first on PATH for this test."""
    bin_ = install_claude(tmp_path, replies)
    monkeypatch.setenv("PATH", f"{bin_}:{os.environ['PATH']}")
    return bin_


def calls_made(bin_: pathlib.Path) -> tuple[Call, ...]:
    seen = bin_ / "seen"
    n = int((seen / "n").read_text()) if (seen / "n").exists() else 0
    return tuple(Call(argv=tuple((seen / f"argv-{i}").read_text().split("\0")[:-1]), cwd=(seen / f"cwd-{i}").read_text().strip()) for i in range(1, n + 1))


def repository_of(root: pathlib.Path, files: Mapping[str, str]) -> None:
    """A git repository at `root` holding exactly `files`, in one commit."""
    root.mkdir()
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text)
    for a in (("init", "-q", "-b", "main"), ("config", "user.name", "t"), ("config", "user.email", "t@t"), ("config", "commit.gpgsign", "false"), ("add", "-A"), ("commit", "-q", "-m", "chore: start")):
        sh(root, *a)


def commits_since(root: pathlib.Path, base: str) -> tuple[Committed, ...]:
    shas = sh(root, "rev-list", "--reverse", f"{base}..HEAD").split()
    return tuple(Committed(message=sh(root, "show", "-s", "--format=%B", sha),
                           files={p: sh(root, "show", f"{sha}:{p}") for p in sh(root, "diff-tree", "--no-commit-id", "--name-only", "-r", "--diff-filter=AM", sha).splitlines()},
                           removed=tuple(sh(root, "diff-tree", "--no-commit-id", "--name-only", "-r", "--diff-filter=D", sha).splitlines())) for sha in shas)


def request_path(name: str, file: str = "ask.md") -> str:
    return f"ops/{name}/requests/{file}"


def run_in_sandbox(operation: Callable[[execution.Execution], execution.Succeeded | execution.Failed], files: Mapping[str, str], replies: Sequence[str], *,
                   tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, name: str = "audit", request: str = "", requests: Mapping[str, str] | None = None) -> Sandboxed:
    """Wake the machine as a kernel does, in a fresh repository holding `files` and the request files `requests` (path to text; by default one file asking `name` with the text `request`),
    with the model answering with `replies` in turn. `operation` is what the name `name` stands for; any other name is no operation. Nothing is pulled or pushed."""
    root = tmp_path / "sandbox"
    asked = requests if requests is not None else {request_path(name): request}
    repository_of(root, {**files, **asked})
    base = sh(root, "rev-parse", "HEAD")
    bin_ = script_claude(tmp_path, monkeypatch, replies)
    outcomes = start.run_until_idle(start.Environment(root=str(root), remote=None), lambda n: operation if n == name else None)
    return Sandboxed(outcomes=outcomes, commits=commits_since(root, base), calls=calls_made(bin_), root=root)


def repository_sharing_a_remote(tmp_path: pathlib.Path, files: Mapping[str, str]) -> tuple[pathlib.Path, pathlib.Path, pathlib.Path]:
    """(a bare remote, the repository the machine works in, another person's clone of the remote), all on main and level, holding exactly `files`."""
    bare, work, other = tmp_path / "origin.git", tmp_path / "work", tmp_path / "other"
    repository_of(work, files)
    sh(tmp_path, "init", "-q", "--bare", "-b", "main", str(bare))
    sh(work, "remote", "add", "origin", str(bare))
    sh(work, "push", "-q", "origin", "main")
    sh(tmp_path, "clone", "-q", str(bare), str(other))
    for a in (("config", "user.name", "someone"), ("config", "user.email", "s@s"), ("config", "commit.gpgsign", "false")):
        sh(other, *a)
    return bare, work, other


def ask_from(clone: pathlib.Path, name: str, text: str, file: str) -> str:
    """Ask for an operation from a clone: the request file written, committed and pushed to main. The path of the file."""
    path = request_path(name, file)
    (clone / path).parent.mkdir(parents=True, exist_ok=True)
    (clone / path).write_text(text)
    sh(clone, "add", "--", path)
    sh(clone, "commit", "-q", "-m", f"chore(core): ask {file}")
    sh(clone, "push", "-q", "origin", "main")
    return path
