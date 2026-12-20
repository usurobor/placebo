"""The audit on a sandbox: the real core and the real state machine, real git and files in a temporary folder, only the `claude` command scripted."""
import json
import pathlib

import pytest

from core import _llm
from ops.audit import findings, prompt, run as audit

from repos import ROOT
from sandbox import run_in_sandbox

TRAIL = "| Property | How it failed |\n|---|---|\n| linked | a link led nowhere |\n"
REPOSITORY = {"TRAIL.md": TRAIL, "README.md": "the figure 85% of runs\n", f"ops/audit/{prompt.INSTRUCTION}": (ROOT / "ops" / "audit" / prompt.INSTRUCTION).read_text()}


def prompt_for_the_repository() -> str:
    """What the audit has always sent: its instruction, the form of the reply with an example, and TRAIL.md."""
    instruction = REPOSITORY[f"ops/audit/{prompt.INSTRUCTION}"].strip()
    return "\n\n".join([instruction, _llm.describe(findings.AuditOutput, findings.AuditOutput.example()), "## TRAIL.md\n\n" + TRAIL.strip()])


def reply(*quotes: str) -> str:
    return json.dumps({"findings": [dict(file="README.md", property="linked", sentence="Wrong.", quote=q, quote_file="README.md") for q in quotes], "clean": ["TRAIL.md"]})


def test_the_audit_makes_one_commit_with_the_report_and_the_record(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    done = run_in_sandbox(audit.run, REPOSITORY, [reply("85% of runs", "words that are in no file")], tmp_path=tmp_path, monkeypatch=monkeypatch)
    assert done.outcome.shown_reason is None
    [commit] = done.commits
    assert commit.message.strip() == "audit: 1 findings, 1 left out, against TRAIL.md\n\nTrail: linked"
    assert sorted(commit.files) == sorted(["AUDIT.md", done.outcome.record_path])
    assert "Findings: 1 whose quotation was found in the file named, 1 left out because it was not." in commit.files["AUDIT.md"]
    assert [json.loads(l)["kind"] for l in commit.files[done.outcome.record_path].splitlines()] == ["started", "called", "accepted", "changed"]


def test_the_audit_asks_the_model_once_with_the_prompt_it_always_built_and_the_repository_to_read(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    done = run_in_sandbox(audit.run, REPOSITORY, [reply("85% of runs")], tmp_path=tmp_path, monkeypatch=monkeypatch)
    [call] = done.calls
    assert call.argv[call.argv.index("-p") + 1] == prompt_for_the_repository()
    assert call.argv[call.argv.index("--tools") + 1] == "Read,Glob,Grep" and call.cwd == str(done.root)


def test_a_model_that_never_gives_a_valid_reply_leaves_the_record_alone_in_the_commit(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    done = run_in_sandbox(audit.run, REPOSITORY, ["not json", "still not json"], tmp_path=tmp_path, monkeypatch=monkeypatch)
    [commit] = done.commits
    assert done.outcome.shown_reason is not None and list(commit.files) == [done.outcome.record_path] and len(done.calls) == 2
