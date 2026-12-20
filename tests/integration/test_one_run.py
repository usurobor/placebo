"""No mocks: a real git repository with a bare remote, a fake `claude` that prints a real capture, and one run from start to end."""
import json
import os
import pathlib
import stat
import subprocess

import pytest

from core import execution, llm, repo
from core.shape import Shape

CAPTURES = pathlib.Path(__file__).resolve().parents[1] / "captures"


class Page(Shape):
    title: str


def sh(cwd: pathlib.Path, *a: str) -> str:
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def test_start_generate_publish_end_lands_the_file_and_the_record_in_the_remote(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work, bin_ = tmp_path / "origin.git", tmp_path / "work", tmp_path / "bin"
    sh(tmp_path, "init", "-q", "--bare", "-b", "main", str(bare))
    work.mkdir()
    for a in (("init", "-q", "-b", "main"), ("config", "user.name", "t"), ("config", "user.email", "t@t"), ("config", "commit.gpgsign", "false"), ("remote", "add", "origin", str(bare))):
        sh(work, *a)
    (work / "README.md").write_text("hi\n")
    sh(work, "add", "README.md")
    sh(work, "commit", "-q", "-m", "chore: start")
    sh(work, "push", "-q", "origin", "main")

    printed = json.loads((CAPTURES / "answered.stdout").read_text())
    printed["result"] = '{"title": "Hello"}'
    reply = tmp_path / "reply.json"
    reply.write_text(json.dumps(printed))
    bin_.mkdir()
    fake = bin_ / "claude"
    fake.write_text(f'#!/bin/sh\ncat "{reply}"\n')
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("PATH", f"{bin_}:{os.environ['PATH']}")

    ex = execution.start("page", str(work), "runs", request="make a page", push_to="origin")
    answer = llm.generate("Give a title.\n\n" + llm.describe(Page), output=Page, model="haiku")
    assert isinstance(answer, llm.Answer)
    published = repo.publish((repo.FileText(path="page.md", text=f"# {answer.value.title}\n"),), "feat(page): a page with its title")
    assert isinstance(published, repo.Published) and published.pushed
    execution.end(None)

    assert sh(bare, "rev-parse", "main") == published.sha == sh(work, "rev-parse", "HEAD")
    assert sh(bare, "show", "main:page.md") == "# Hello"
    assert sh(bare, "log", "-1", "--format=%s", "main") == "feat(page): a page with its title"
    record = sh(bare, "show", f"main:{ex.folder}/record.jsonl")
    assert [json.loads(l)["kind"] for l in record.splitlines()] == ["started", "called", "accepted", "published"]
    assert sh(bare, "rev-list", "--count", "main") == "2"      # the run's record did not need a commit of its own
