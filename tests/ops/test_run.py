import pathlib
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo
from unittest.mock import create_autospec

import pytest

from core import execution, llm
from core._llm import Answer
from ops.audit import findings, run as audit_run
from ops.audit.findings import AuditOutput, Finding

ROOT = pathlib.Path(__file__).resolve().parents[2]
TRAIL = "| Property | How it failed |\n|---|---|\n| linked | a link led nowhere |\n"
INSTRUCTION = (ROOT / "ops" / "audit" / "instruction.md").read_text()
TREE = {"TRAIL.md": TRAIL + "\n", "README.md": "the figure 85% of runs", "ops/audit/instruction.md": INSTRUCTION}
STARTED = datetime(2026, 12, 20, 9, 5, 59, tzinfo=ZoneInfo("America/New_York"))
THIS = execution.Execution(id="i", name="audit", root="/nowhere", folder="ops/audit/runs/i", files=TREE, head="abc1234", started=STARTED)


def finding(quote: str) -> Finding:
    return Finding(file="README.md", property="linked", sentence="Wrong.", quote=quote, quote_file="README.md")


def answer(*fs: Finding, turns: int | None = 7, cost: float | None = 0.12345) -> Answer[AuditOutput]:
    return Answer(value=AuditOutput(findings=fs, clean=("GLOSSARY.md",)), attempts=1, cost_usd=cost, turns=turns, models=("m",))


def stand_in(monkeypatch: pytest.MonkeyPatch, generated: object) -> Any:
    stub = create_autospec(llm.generate, return_value=generated)
    monkeypatch.setattr(llm, "generate", stub)
    return stub


def test_an_answer_is_returned_as_the_change_audit_md_with_its_message(monkeypatch: pytest.MonkeyPatch) -> None:
    stand_in(monkeypatch, answer(finding("85% of runs"), finding("not in the file")))
    result = audit_run.run(THIS)
    checked = findings.marked(answer(finding("85% of runs"), finding("not in the file")).value, TREE)
    assert isinstance(result, execution.Change) and list(result.files) == ["AUDIT.md"] and result.message == findings.message(checked)
    text = result.files["AUDIT.md"]
    assert "Run 20 Dec 2026, 09:05 ET on commit `abc1234` by one fresh copy of `sonnet` with read-only tools" in text
    assert "Turns: 7. Cost: $0.1235. Findings: 1 whose quotation was found in the file named, 1 left out because it was not." in text


def test_a_call_that_reports_no_turns_or_cost_is_reported_as_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    stand_in(monkeypatch, answer(turns=None, cost=None))
    result = audit_run.run(THIS)
    assert isinstance(result, execution.Change) and "Turns: unknown. Cost: unknown." in result.files["AUDIT.md"]


def test_a_failure_of_the_call_is_a_failure_with_its_reason_and_no_change(monkeypatch: pytest.MonkeyPatch) -> None:
    stand_in(monkeypatch, llm.Failed(reason="the call timed out after 1800 seconds", attempts=1, cost_usd=None))
    assert audit_run.run(THIS) == execution.Failed(reason="the call timed out after 1800 seconds")


def test_audit_reads_the_files_and_the_head_it_is_given_and_nothing_else(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = stand_in(monkeypatch, answer())
    result = audit_run.run(THIS.model_copy(update={"head": "fedcba9"}))
    assert isinstance(result, execution.Change) and "on commit `fedcba9`" in result.files["AUDIT.md"]
    assert stub.call_args.args[0] == audit_run.prompt_for(INSTRUCTION, TRAIL)


def test_the_model_may_read_the_files_with_the_turns_and_attempts_audit_has_always_used(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = stand_in(monkeypatch, answer())
    audit_run.run(THIS)
    stub.assert_called_once()
    (prompt,), kw = stub.call_args
    assert {k: kw[k] for k in ("output", "model", "may_read_files", "max_turns", "attempts")} == dict(
        output=AuditOutput, model="sonnet", may_read_files=True, max_turns=110, attempts=2)
    assert prompt == audit_run.prompt_for(INSTRUCTION, TRAIL)


def test_the_prompt_is_character_for_character_what_the_legacy_step_built() -> None:
    from legacy import step as legacy_step
    from legacy.shapes import wire_of
    instruction = INSTRUCTION.strip()
    form = wire_of(AuditOutput, AuditOutput.example(), AuditOutput.model_json_schema).shown()
    old = legacy_step.build_input(instruction, form, (legacy_step.FileText(path="TRAIL.md", text=TRAIL + "\n"),), "")
    assert audit_run.prompt_for(INSTRUCTION, TRAIL + "\n") == old


def test_the_check_handed_to_generate_refuses_what_problem_refuses(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = stand_in(monkeypatch, answer())
    audit_run.run(THIS)
    check = stub.call_args.kwargs["check"]
    bad = AuditOutput(findings=(finding("x").model_copy(update={"file": "NO-SUCH.md"}),), clean=())
    good = answer(finding("85% of runs")).value
    assert check(bad) == findings.problem(bad, TREE) and check(bad) is not None
    assert check(good) is None
