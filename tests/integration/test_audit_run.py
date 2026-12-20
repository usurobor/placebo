"""No stand-ins: this repository's tracked files as a fresh git repository with a bare remote, a fake `claude` that prints a valid result, and the audit run by the kernel."""
import json
import os
import pathlib
import shutil
import stat
import subprocess
import sys

from core import trail

ROOT = pathlib.Path(__file__).resolve().parents[2]
CAPTURES = ROOT / "tests" / "captures"


def sh(cwd: pathlib.Path, *a: str) -> str:
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def copy_of_the_tracked_files(work: pathlib.Path) -> None:
    for p in subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\0"):
        if p and (ROOT / p).is_file():      # a file removed from the working tree and not yet committed is not copied
            (work / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / p, work / p)


def test_the_kernel_runs_the_audit_and_the_report_and_the_record_land_in_the_remote(tmp_path: pathlib.Path) -> None:
    bare, work, bin_ = tmp_path / "origin.git", tmp_path / "work", tmp_path / "bin"
    sh(tmp_path, "init", "-q", "--bare", "-b", "main", str(bare))
    work.mkdir()
    copy_of_the_tracked_files(work)
    for a in (("init", "-q", "-b", "main"), ("config", "user.name", "t"), ("config", "user.email", "t@t"), ("config", "commit.gpgsign", "false"), ("remote", "add", "origin", str(bare))):
        sh(work, *a)
    sh(work, "add", "-A")
    sh(work, "commit", "-q", "-m", "chore: start")
    sh(work, "push", "-q", "origin", "main")
    assert subprocess.run(["git", "config", "core.hooksPath"], cwd=work, capture_output=True).stdout == b""      # the hooks are not enabled here

    prop = sorted(trail.words((work / "TRAIL.md").read_text()))[0]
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
    done = subprocess.run([sys.executable, "-m", "kernel", "run", "audit", "--push", "origin"], cwd=work, env=env, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.startswith("audit: succeeded; record: ops/audit/runs/")

    head = sh(bare, "rev-parse", "main")
    assert head == sh(work, "rev-parse", "HEAD")
    report = sh(bare, "show", "main:AUDIT.md")
    assert "Findings: 1 whose quotation was found in the file named, 1 left out because it was not." in report
    assert sh(bare, "log", "-1", "--format=%s", "main") == "audit: 1 findings, 1 unverified, against TRAIL.md"
    assert sh(bare, "rev-list", "--count", "main") == "2"      # the report and the record are one commit
    [record] = sh(bare, "ls-tree", "-r", "--name-only", "main", "--", "ops/audit/runs").splitlines()[-1:]
    assert record.endswith("/record.jsonl") and record.startswith("ops/audit/runs/")
    kinds = [json.loads(l)["kind"] for l in sh(bare, "show", f"main:{record}").splitlines()]
    assert kinds == ["started", "called", "accepted", "published"]
    assert sh(work, "status", "--porcelain", "--", "ops/audit/runs") == ""
