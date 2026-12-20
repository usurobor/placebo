import pathlib
import re
from typing import Any
from unittest.mock import create_autospec

import pytest

from core import execution, llm, repo
from core.tree import FileText, Tree
from ops.audit import findings, run as audit_run
from ops.audit.findings import AuditOutput, Finding

ROOT = pathlib.Path(__file__).resolve().parents[2]
TRAIL = "| Property | How it failed |\n|---|---|\n| linked | a link led nowhere |\n"
TREE = Tree(files=(FileText(path="TRAIL.md", text=TRAIL + "\n"), FileText(path="README.md", text="the figure 85% of runs")))
THIS = execution.Execution(id="i", name="audit", root="/nowhere", folder="ops/audit/runs/i")


def finding(quote: str) -> Finding:
    return Finding(file="README.md", property="linked", sentence="Wrong.", quote=quote, quote_file="README.md")


def answer(*fs: Finding, turns: int | None = 7, cost: float | None = 0.12345) -> llm.Answer[AuditOutput]:
    return llm.Answer(value=AuditOutput(findings=fs, clean=("GLOSSARY.md",)), attempts=1, cost_usd=cost, turns=turns, models=("m",))


def stand_in(monkeypatch: pytest.MonkeyPatch, generated: object, published: object = None) -> dict[str, Any]:
    stubs = {"generate": create_autospec(llm.generate, return_value=generated), "read": create_autospec(repo.read, return_value=TREE),
             "publish": create_autospec(repo.publish, return_value=published or repo.Published(sha="s", pushed=True)), "head": create_autospec(repo.head, return_value="abc1234")}
    monkeypatch.setattr(llm, "generate", stubs["generate"])
    for name in ("read", "publish", "head"):
        monkeypatch.setattr(repo, name, stubs[name])
    return stubs


def test_an_answer_is_published_once_as_audit_md_with_its_message(monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stand_in(monkeypatch, answer(finding("85% of runs"), finding("not in the file")))
    assert audit_run.run(THIS) is None
    stubs["publish"].assert_called_once()
    (files, message), _ = stubs["publish"].call_args
    checked = findings.marked(answer(finding("85% of runs"), finding("not in the file")).value, TREE)
    assert [f.path for f in files] == ["AUDIT.md"] and message == findings.message(checked)
    text = files[0].text
    assert re.search(r"Run \d\d \w{3} 2\d{3}, \d\d:\d\d ET on commit `abc1234` by one fresh copy of `sonnet` with read-only tools", text)
    assert "Turns: 7. Cost: $0.1235. Findings: 1 whose quotation was found in the file named, 1 left out because it was not." in text


def test_a_call_that_reports_no_turns_or_cost_is_reported_as_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stand_in(monkeypatch, answer(turns=None, cost=None))
    assert audit_run.run(THIS) is None
    assert "Turns: 0. Cost: $0.0." in stubs["publish"].call_args[0][0][0].text


def test_a_failure_of_the_call_publishes_nothing_and_is_the_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stand_in(monkeypatch, llm.Failure(reason="the call timed out after 1800 seconds", attempts=1, cost_usd=None))
    assert audit_run.run(THIS) == "the call timed out after 1800 seconds"
    stubs["publish"].assert_not_called()
    stubs["head"].assert_not_called()


def test_a_publish_that_fails_is_the_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    stand_in(monkeypatch, answer(finding("85% of runs")), published=repo.Failed(reason="git push was refused again after a rebase: x"))
    assert audit_run.run(THIS) == "git push was refused again after a rebase: x"


def test_the_model_tools_turns_attempts_and_place_are_the_ones_audit_has_always_used(monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stand_in(monkeypatch, answer())
    audit_run.run(THIS)
    stubs["generate"].assert_called_once()
    (prompt,), kw = stubs["generate"].call_args
    assert {k: kw[k] for k in ("output", "model", "tools", "max_turns", "in_repo", "attempts")} == dict(
        output=AuditOutput, model="sonnet", tools=("Read", "Glob", "Grep"), max_turns=110, in_repo=True, attempts=2)
    assert prompt == audit_run.prompt_for(TRAIL)


def test_the_prompt_is_character_for_character_what_the_legacy_step_built() -> None:
    from legacy import step as legacy_step
    from legacy.shapes import wire_of
    instruction = (ROOT / "ops" / "audit" / "instruction.md").read_text().strip()
    form = wire_of(AuditOutput, AuditOutput.example(), AuditOutput.model_json_schema).shown()
    old = legacy_step.build_input(instruction, form, (legacy_step.FileText(path="TRAIL.md", text=TRAIL + "\n"),), "")
    assert audit_run.prompt_for(TRAIL + "\n") == old and audit_run.instruction() == instruction


def test_the_check_handed_to_generate_refuses_what_problem_refuses(monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stand_in(monkeypatch, answer())
    audit_run.run(THIS)
    check = stubs["generate"].call_args.kwargs["check"]
    bad = AuditOutput(findings=(finding("x").model_copy(update={"file": "NO-SUCH.md"}),), clean=())
    good = answer(finding("85% of runs")).value
    assert check(bad) == findings.problem(bad, TREE) and check(bad) is not None
    assert check(good) is None
