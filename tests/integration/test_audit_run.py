"""No stand-ins: this repository's tracked files as a fresh git repository with a bare remote, a fake `claude` that prints a valid result, and the audit run by the kernel."""
import json
import os
import pathlib
import stat
import subprocess
import sys

from core import trail

from repos import CAPTURES, repository_with_remote, sh



def test_the_kernel_runs_the_audit_and_the_report_and_the_record_land_in_the_remote(tmp_path: pathlib.Path) -> None:
    bare, work = repository_with_remote(tmp_path)
    bin_ = tmp_path / "bin"
    assert sh(work, "config", "core.hooksPath") == "kernel/hooks"      # the real commit-msg and pre-push hooks judge every commit and push below

    prop = sorted(trail.properties((work / "TRAIL.md").read_text()))[0]
    found = dict(file="TRAIL.md", property=prop, sentence="One sentence.", quote="Trail of failures", quote_file="TRAIL.md")
    missed = dict(file="TRAIL.md", property=prop, sentence="Another.", quote="words that are in no file at all", quote_file="TRAIL.md")
    printed = json.loads((CAPTURES / "answered.stdout").read_text())
    printed["result"] = json.dumps({"findings": [found, missed], "clean": ["GLOSSARY.md"]})
    reply = tmp_path / "reply.json"
    reply.write_text(json.dumps(printed))
    bin_.mkdir()
    fake = bin_ / "claude"
    fake.write_text(f'#!/bin/sh\ncat "{reply}"\n')
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)

    env = {**os.environ, "PATH": f"{bin_}:{os.environ['PATH']}", "PYTHONPATH": ""}
    done = subprocess.run([sys.executable, "-m", "kernel.cli", "run", "audit", "--push", "origin"], cwd=work, env=env, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.startswith("audit: succeeded; record: ops/audit/runs/")

    head = sh(bare, "rev-parse", "main")
    assert head == sh(work, "rev-parse", "HEAD")
    report = sh(bare, "show", "main:AUDIT.md")
    assert "Findings: 1 whose quotation was found in the file named, 1 left out because it was not." in report
    assert sh(bare, "log", "-1", "--format=%s", "main") == "audit: 1 findings, 1 left out, against TRAIL.md"
    assert sh(bare, "rev-list", "--count", "main") == "2"      # the start, and ONE commit for the run: the report and the record together
    changed = sh(bare, "diff-tree", "--no-commit-id", "--name-only", "-r", "main").splitlines()
    [record] = [p for p in changed if p.endswith("/record.jsonl")]
    assert sorted(changed) == sorted(["AUDIT.md", record]) and record.startswith("ops/audit/runs/")
    kinds = [json.loads(l)["kind"] for l in sh(bare, "show", f"main:{record}").splitlines()]
    assert kinds == ["started", "called", "accepted", "changed"]
    assert sh(work, "show", f"HEAD:{record}") == (work / record).read_text().strip()      # the committed record is the one on disk
    assert sh(work, "status", "--porcelain", "--", "ops/audit/runs") == ""


def test_the_hooks_of_the_temporary_repository_do_refuse_what_the_push_rules_refuse(tmp_path: pathlib.Path) -> None:
    """The proof that the test above is not vacuous: a changed record in a repository like that one is refused by its pre-push hook."""
    bare, work = repository_with_remote(tmp_path)
    record = work / "ops" / "audit" / "runs" / "x" / "record.jsonl"
    record.parent.mkdir(parents=True)
    record.write_text("one\n")
    sh(work, "add", "-A")
    sh(work, "commit", "-q", "-m", "chore(audit): a record")
    sh(work, "push", "-q", "origin", "main")
    record.write_text("one\ntwo\n")
    sh(work, "commit", "-q", "-am", "chore(audit): a record, amended")
    refused = subprocess.run(["git", "push", "origin", "main"], cwd=work, capture_output=True, text=True)
    assert refused.returncode != 0 and "under a runs/ folder" in refused.stderr
    bad_message = subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", "not a schema message"], cwd=work, capture_output=True, text=True)
    assert bad_message.returncode != 0
