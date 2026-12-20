"""The audit on a sandbox: the real core and the real state machine, real git and files in a temporary folder, only the `claude` command scripted."""
import json
import pathlib
from collections.abc import Callable

import pytest

from core import _llm, execution, files
from core.commit import Commit
from ops.audit import ask, findings, report, run as audit

from repos import ROOT
from sandbox import run_in_sandbox

TRAIL = "| Property | How it failed |\n|---|---|\n| linked | a link led nowhere |\n"
REPOSITORY = {"TRAIL.md": TRAIL, "README.md": "the figure 85% of runs\n", f"ops/audit/{ask.INSTRUCTION}": (ROOT / "ops" / "audit" / ask.INSTRUCTION).read_text(),
              f"ops/audit/{report.TEMPLATE}": (ROOT / "ops" / "audit" / report.TEMPLATE).read_text()}


def prompt_for_the_repository() -> str:
    """What the audit has always sent: its instruction, the form of the reply with an example, and TRAIL.md."""
    instruction = REPOSITORY[f"ops/audit/{ask.INSTRUCTION}"].strip()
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
    assert [json.loads(l)["kind"] for l in commit.files[done.outcome.record_path].splitlines()] == ["started", "called", "accepted", "wrote", "changed"]


def test_the_audit_asks_the_model_once_with_the_prompt_it_always_built_and_the_repository_to_read(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    done = run_in_sandbox(audit.run, REPOSITORY, [reply("85% of runs")], tmp_path=tmp_path, monkeypatch=monkeypatch)
    [call] = done.calls
    assert call.argv[call.argv.index("-p") + 1] == prompt_for_the_repository()
    assert call.argv[call.argv.index("--tools") + 1] == "Read,Glob,Grep" and call.cwd == str(done.root)


def test_a_model_that_never_gives_a_valid_reply_leaves_the_record_alone_in_the_commit(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    done = run_in_sandbox(audit.run, REPOSITORY, ["not json", "still not json"] * 3, tmp_path=tmp_path, monkeypatch=monkeypatch)
    [commit] = done.commits
    assert done.outcome.shown_reason is not None and list(commit.files) == [done.outcome.record_path] and len(done.calls) == 6      # two model calls in each of three attempts
    assert done.outcome.shown_reason.startswith("3 attempts were made, and the last one met this fault: ")
    failed = json.loads(commit.files[done.outcome.record_path].splitlines()[-1])
    assert failed["kind"] == "failed" and failed["reason"] == done.outcome.shown_reason and "Traceback" not in failed["reason"]      # a failed model call is a fault, not a crash


def writes_then(outcome: str) -> Callable[[execution.Execution], execution.Succeeded]:
    """An operation that writes a tracked file and a new one, then fails (`outcome` "fails"), or tries a write core refuses (`outcome` is the path)."""
    def operation(this: execution.Execution) -> execution.Succeeded:
        files.write("README.md", "rewritten\n")
        files.write("AUDIT.md", "report\n")
        if outcome == "fails":
            raise execution.Fault("not today")
        files.write(outcome, "x")
        return execution.Succeeded(message=Commit(type="feat", scope="audit", subject="unreachable"))
    return operation


def test_an_operation_that_writes_a_file_and_then_fails_leaves_it_as_it_was_and_commits_the_record_alone(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    done = run_in_sandbox(writes_then("fails"), REPOSITORY, [], tmp_path=tmp_path, monkeypatch=monkeypatch)
    [commit] = done.commits
    assert done.outcome.shown_reason == "3 attempts were made, and the last one met this fault: not today" and list(commit.files) == [done.outcome.record_path]
    assert (done.root / "README.md").read_text() == REPOSITORY["README.md"] and not (done.root / "AUDIT.md").exists()
    assert [json.loads(l)["kind"] for l in commit.files[done.outcome.record_path].splitlines()] == ["started", "wrote", "wrote", "faulted", "wrote", "wrote", "faulted", "wrote", "wrote", "failed"]


@pytest.mark.parametrize("path", ["ops/audit/runs/x/record.jsonl", "ops/audit/requests/b.md", "../outside.md", "/tmp/outside.md"])
def test_a_write_under_runs_or_requests_or_outside_the_repository_is_refused_and_the_run_fails_with_the_files_put_back(path: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    done = run_in_sandbox(writes_then(path), REPOSITORY, [], tmp_path=tmp_path, monkeypatch=monkeypatch)
    [commit] = done.commits
    assert done.outcome.shown_reason is not None and done.outcome.shown_reason.startswith("ValueError: ") and list(commit.files) == [done.outcome.record_path]
    assert (done.root / "README.md").read_text() == REPOSITORY["README.md"] and not (done.root / "AUDIT.md").exists() and not (tmp_path / "outside.md").exists()
