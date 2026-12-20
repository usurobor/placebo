"""No mocks: a real git repository with a bare remote, a fake `claude` that prints a real capture, and one run from start to end."""
import json
import os
import pathlib
import stat
from collections.abc import Callable

import pytest

from core import execution, llm, start
from core._execution import State
from core.commit import Commit
from core.files import FileText
from core.shape import Shape

from repos import CAPTURES, repository_with_remote, sh

class Page(Shape):
    title: str


def fake_claude(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, result: str) -> None:
    printed = json.loads((CAPTURES / "answered.stdout").read_text())
    printed["result"] = result
    reply = tmp_path / "reply.json"
    reply.write_text(json.dumps(printed))
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    fake = bin_ / "claude"
    fake.write_text(f'#!/bin/sh\ncat "{reply}"\n')
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("PATH", f"{bin_}:{os.environ['PATH']}")


def page_operation(message: Commit) -> Callable[[execution.Execution], execution.Change | execution.Failed]:
    def operation(this: execution.Execution) -> execution.Change | execution.Failed:
        answer = llm.generate("Give a title.\n\n" + llm.describe(Page), output=Page, model="haiku")
        if isinstance(answer, llm.Failed):
            return execution.Failed(reason=answer.reason)
        return execution.Change(files=(FileText(path="page.md", text=f"# {answer.value.title}\n"),), message=message)
    return operation


def names_in(root: pathlib.Path, rev: str) -> list[str]:
    return sh(root, "diff-tree", "--no-commit-id", "--name-only", "-r", rev).splitlines()


def test_one_run_lands_the_file_and_the_record_in_one_commit_in_the_remote(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work = repository_with_remote(tmp_path)
    assert sh(work, "config", "core.hooksPath") == "kernel/hooks"      # the real commit-msg and pre-push hooks judge every commit and push below
    fake_claude(tmp_path, monkeypatch, '{"title": "Hello"}')

    outcome = start.run(page_operation(Commit(type="feat", scope="core", subject="a page with its title")), name="core", env=start.Environment(root=str(work), remote="origin", request="make a page"))
    assert outcome.final_state is State.PUSHED and outcome.shown_reason is None

    assert sh(bare, "rev-parse", "main") == sh(work, "rev-parse", "HEAD")
    assert sh(bare, "show", "main:page.md") == "# Hello"
    assert sh(bare, "rev-list", "--count", "main") == "2"      # the start, and ONE commit for the run
    assert sh(bare, "log", "-1", "--format=%s", "main") == "feat(core): a page with its title"      # the operation's message
    assert sorted(names_in(bare, "main")) == sorted(["page.md", outcome.record_path])      # the report and the record folder, together
    record = sh(bare, "show", f"main:{outcome.record_path}")
    assert [json.loads(l)["kind"] for l in record.splitlines()] == ["started", "called", "accepted", "changed"]
    assert (work / outcome.record_path).read_text().strip() == record      # the committed record is the one on disk
    assert sh(work, "status", "--porcelain") == ""


def test_a_run_on_a_repository_with_no_remote_still_makes_its_one_commit(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work = repository_with_remote(tmp_path)
    fake_claude(tmp_path, monkeypatch, '{"title": "Hello"}')
    outcome = start.run(page_operation(Commit(type="feat", scope="core", subject="a page with its title")), name="core", env=start.Environment(root=str(work), remote=None, request=""))
    assert outcome.final_state is State.COMMITTED
    assert sh(work, "rev-list", "--count", "HEAD") == "2" and sh(work, "rev-list", "--count", "main") == "2"
    assert sh(bare, "rev-list", "--count", "main") == "1"      # nothing was pushed
    assert sorted(names_in(work, "HEAD")) == sorted(["page.md", outcome.record_path])


def test_a_failure_commits_the_record_alone(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work = repository_with_remote(tmp_path)
    fake_claude(tmp_path, monkeypatch, "not json at all")
    outcome = start.run(page_operation(Commit(type="feat", scope="core", subject="never used")), name="core", env=start.Environment(root=str(work), remote="origin", request=""))
    assert outcome.final_state is State.PUSHED and outcome.shown_reason is not None
    assert sh(bare, "rev-list", "--count", "main") == "2"
    assert sh(bare, "log", "-1", "--format=%s", "main") == "chore(core): a run that committed nothing, record only"
    assert names_in(bare, "main") == [outcome.record_path]
    assert json.loads(sh(bare, "show", f"main:{outcome.record_path}").splitlines()[-1])["kind"] == "failed"
    assert sh(work, "status", "--porcelain") == ""


def test_a_commit_message_the_hook_refuses_fails_the_run_and_leaves_nothing_staged_or_written(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work = repository_with_remote(tmp_path)
    fake_claude(tmp_path, monkeypatch, '{"title": "Hello"}')
    outcome = start.run(page_operation(Commit(type="run", scope="core", subject="a scope the repository does not hold")), name="core", env=start.Environment(root=str(work), remote="origin", request=""))
    assert outcome.final_state is State.PUSHED      # the record of the failed run is committed and pushed
    assert outcome.shown_reason is not None and "git commit of the change was refused" in outcome.shown_reason and "scope 'core' is not one of" in outcome.shown_reason
    assert not (work / "page.md").exists() and sh(work, "diff", "--cached", "--name-only") == "" and sh(work, "status", "--porcelain") == ""
    assert sh(work, "rev-list", "--count", "HEAD") == "2"      # the start, and the record alone
    assert names_in(work, "HEAD") == [outcome.record_path]
    assert [json.loads(l)["kind"] for l in sh(work, "show", f"HEAD:{outcome.record_path}").splitlines()] == ["started", "called", "accepted", "changed", "failed"]
