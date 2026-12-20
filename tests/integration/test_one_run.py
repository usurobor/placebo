"""No mocks: a real git repository with a bare remote, a fake `claude` that prints a real capture, and one run from start to end."""
import json
import os
import pathlib
import stat
import subprocess

import pytest

from core import execution, llm, repo
from core.shape import Shape

from repos import CAPTURES, repository_with_remote, sh

class Page(Shape):
    title: str


def test_start_generate_commit_close_push_lands_the_file_and_the_record_in_the_remote(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work = repository_with_remote(tmp_path)
    bin_ = tmp_path / "bin"
    assert sh(work, "config", "core.hooksPath") == "kernel/hooks"      # the real commit-msg and pre-push hooks judge every commit and push below

    printed = json.loads((CAPTURES / "answered.stdout").read_text())
    printed["result"] = '{"title": "Hello"}'
    reply = tmp_path / "reply.json"
    reply.write_text(json.dumps(printed))
    bin_.mkdir()
    fake = bin_ / "claude"
    fake.write_text(f'#!/bin/sh\ncat "{reply}"\n')
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("PATH", f"{bin_}:{os.environ['PATH']}")

    ex = execution.start("core", str(work), "runs", request="make a page", push_to="origin")
    answer = llm.generate("Give a title.\n\n" + llm.describe(Page), output=Page, model="haiku")
    assert isinstance(answer, llm.Answer)
    committed = repo.commit((repo.FileText(path="page.md", text=f"# {answer.value.title}\n"),), "feat(core): a page with its title")
    assert isinstance(committed, repo.Committed) and sh(bare, "rev-list", "--count", "main") == "1"      # nothing is pushed by commit
    execution.close(None)
    assert sh(bare, "rev-list", "--count", "main") == "1"      # nor by close
    assert repo.push() == repo.Pushed(pushed=True)

    assert sh(bare, "rev-parse", "main") == sh(work, "rev-parse", "HEAD")
    assert sh(bare, "show", "main:page.md") == "# Hello"
    assert sh(bare, "log", "-2", "--format=%s", "main").splitlines() == ["chore(core): the record of a run that committed its result", "feat(core): a page with its title"]
    record = sh(bare, "show", f"main:{ex.folder}/record.jsonl")
    assert [json.loads(l)["kind"] for l in record.splitlines()] == ["started", "called", "accepted", "committed"]
    assert (work / ex.folder / "record.jsonl").read_text().strip() == record      # the committed record is the one on disk
    assert sh(bare, "rev-list", "--count", "main") == "3"
