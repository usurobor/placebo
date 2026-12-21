import pathlib
from datetime import datetime
from typing import Any
from unittest.mock import create_autospec
from zoneinfo import ZoneInfo

import pytest

from core import _llm, commit, execution, files, llm, template
from ops.audit import ask, findings, report, run as audit
from ops.audit.findings import AuditOutput, CheckedFinding, Finding

ROOT = pathlib.Path(__file__).resolve().parents[2]
TRAIL_MD = "| Property | How it failed |\n|---|---|\n| linked | a link led nowhere |\n| fair | a comparison was not |\n"
INSTRUCTION_MD = (ROOT / "ops" / "audit" / "instruction.md").read_text()
TREE = {"TRAIL.md": TRAIL_MD, "README.md": "See  the\nfigure 85% of runs here.\n", "a/b.md": "x", "ops/audit/instruction.md": INSTRUCTION_MD}
STARTED = datetime(2026, 12, 20, 9, 5, 59, tzinfo=ZoneInfo("America/New_York"))
THIS = execution.Execution(id="i", name="audit", root="/nowhere", folder="ops/audit/runs/i", files=TREE, own_files={"instruction.md": INSTRUCTION_MD, report.TEMPLATE: (ROOT / "ops" / "audit" / report.TEMPLATE).read_text()}, head="abc1234", started=STARTED)


def finding(**kw: object) -> Finding:
    base: dict[str, object] = dict(file="README.md", property="linked", sentence="It is wrong.", quote="85% of runs", quote_file="README.md")
    return Finding(**{**base, **kw})  # type: ignore[arg-type]


def out(*fs: Finding, clean: tuple[str, ...] = ()) -> AuditOutput:
    return AuditOutput(findings=fs, clean=clean)


def answer(value: AuditOutput | None = None, turns: int | None = 7, cost: float | None = 0.12345) -> _llm.Answer[AuditOutput]:
    return _llm.Answer(value=value or out(clean=("GLOSSARY.md",)), attempts=1, cost_usd=cost, turns=turns, models=("m",))


def report_of(value: AuditOutput, checked: tuple[CheckedFinding, ...], turns: int | None = 1, cost: float | None = 0.5, this: execution.Execution = THIS) -> str:
    return template.render(this.own_files[report.TEMPLATE], report.report_data(checked, answer(value, turns, cost), this))


def prompt_of(instruction: str, trail_md: str) -> str:
    return ask.prompt(THIS.model_copy(update={"own_files": {ask.INSTRUCTION: instruction}, "files": {**TREE, "TRAIL.md": trail_md}}))


def stand_in(monkeypatch: pytest.MonkeyPatch, generated: object) -> Any:
    stub = create_autospec(llm.generate, return_value=generated)
    monkeypatch.setattr(llm, "generate", stub)
    return stub


def written_by(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """core's write replaced by a record of what was asked: path to text."""
    asked: dict[str, str] = {}
    monkeypatch.setattr(files, "write", lambda path, text: asked.update({path: text}))
    return asked


# ---- reason_refused -------------------------------------------------------------------------------------------------

def test_an_output_of_findings_that_name_real_files_and_known_properties_is_accepted() -> None:
    assert findings.reason_refused(out(finding(), finding(file="a/b.md", property="fair")), TREE) is None
    assert findings.reason_refused(out(), TREE) is None
    assert findings.reason_refused(AuditOutput.example(), {**TREE, "GLOSSARY.md": "g"}) is None


@pytest.mark.parametrize("path", ["NO-SUCH.md", "../README.md", "/README.md", "a/../../README.md"])
def test_a_file_that_is_not_in_the_repository_refuses_the_whole_output(path: str) -> None:
    why = findings.reason_refused(out(finding(), finding(file=path)), TREE)
    assert why is not None and repr(path) in why and "not a file of the repository" in why


def test_a_property_that_is_not_a_row_and_not_declared_refuses_the_output() -> None:
    why = findings.reason_refused(out(finding(property="vague")), TREE)
    assert why is not None and "'vague' is not a row of TRAIL.md and is not declared in new_property" in why


def test_a_new_property_must_equal_the_property_and_not_be_a_row() -> None:
    assert findings.reason_refused(out(finding(property="vague", new_property="vague")), TREE) is None
    differs = findings.reason_refused(out(finding(property="vague", new_property="other")), TREE)
    assert differs is not None and "must equal property 'vague'" in differs
    row = findings.reason_refused(out(finding(property="linked", new_property="linked")), TREE)
    assert row is not None and "not be a row of TRAIL.md" in row


def test_the_first_reason_found_is_the_one_given() -> None:
    why = findings.reason_refused(out(finding(property="vague"), finding(file="NO-SUCH.md")), TREE)
    assert why is not None and "'vague'" in why


def test_a_clean_file_that_is_not_in_the_repository_or_has_a_finding_refuses_the_output() -> None:
    gone = findings.reason_refused(out(clean=("NO-SUCH.md",)), TREE)
    assert gone is not None and "'NO-SUCH.md'" in gone and "clean" in gone
    both = findings.reason_refused(out(finding(file="a/b.md"), clean=("a/b.md",)), TREE)
    assert both is not None and "'a/b.md'" in both and "finding" in both
    assert findings.reason_refused(out(finding(), clean=("a/b.md",)), TREE) is None


def test_a_file_called_dot_dot_foo_is_a_file_of_the_repository() -> None:
    tree = {**TREE, "..foo": "x"}
    assert findings.file_text(tree, "..foo") == "x" and findings.file_text(tree, "../foo") is None and findings.file_text(tree, "..") is None
    assert findings.reason_refused(out(finding(file="..foo")), tree) is None


# ---- with_quotation_checked -----------------------------------------------------------------------------------------

def test_a_quotation_is_found_whatever_its_whitespace_and_missed_when_it_is_not_in_the_file() -> None:
    got = findings.get_findings(out(finding(quote="See the figure 85%"), finding(quote="words in no file"), finding(quote="x", quote_file="a/b.md"),
                                           finding(quote="x", quote_file="NO-SUCH.md"), finding(quote="x", quote_file="../README.md"), finding(quote="x", quote_file="/a/b.md")), TREE)
    assert [f.quote_found for f in got] == [True, False, True, False, False, False]
    assert all(isinstance(f, CheckedFinding) for f in got) and got[0].sentence == "It is wrong."


def test_a_quotation_is_looked_for_in_the_file_it_names_and_not_the_file_of_the_finding() -> None:
    assert findings.get_findings(out(finding(file="a/b.md", quote="85% of runs", quote_file="README.md")), TREE)[0].quote_found


# ---- report ---------------------------------------------------------------------------------------------------------

def checked_two() -> tuple[CheckedFinding, ...]:
    link = "See [F](../FINDINGS.md) for more."
    return findings.get_findings(out(finding(sentence=link, quote="[F](../FINDINGS.md)", quote_file="FINDINGS.md"), finding(quote="not in the file")),
                                 {**TREE, "FINDINGS.md": "a [F](../FINDINGS.md) b"})


def test_the_report_opens_by_saying_what_was_found_and_does_not_claim_verification() -> None:
    text = report_of(out(clean=("GLOSSARY.md", "INBOX.md")), checked_two(), 51, 0.6189)
    assert text.startswith("# Audit\n\nRun 20 Dec 2026, 09:05 ET on commit `abc1234` by one fresh copy of `sonnet` with read-only tools, "
                           "from its own instruction file. Turns: 51. Cost: $0.6189. "
                           "Findings: 1 whose quotation was found in the file named, 1 left out because it was not.\n\n"
                           "Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.\n")
    assert "verified" not in text.lower()


def test_the_report_rounds_the_cost_to_four_places() -> None:
    assert "Cost: $0.1235." in report_of(out(), (), 7, 0.12345)


def test_the_report_prints_the_cost_to_four_places_always() -> None:
    assert "Cost: $0.1000." in report_of(out(), (), 7, 0.1)
    assert "Cost: $0.0000." in report_of(out(), (), 7, 0.0)
    assert "Cost: $2.0000." in report_of(out(), (), 7, 2)


def test_the_report_says_unknown_for_a_turn_count_or_a_cost_that_is_none_and_never_zero() -> None:
    head = report_of(out(), (), None, None).splitlines()[2]
    assert "Turns: unknown. Cost: unknown. Findings:" in head and "$" not in head
    assert "Turns: 4. Cost: unknown." in report_of(out(), (), 4, None)
    assert "Turns: unknown. Cost: $0.0000." in report_of(out(), (), None, 0.0)      # a known zero is still written as a number


def test_the_report_does_not_know_where_the_instruction_file_is() -> None:
    elsewhere = THIS.model_copy(update={"folder": "operations/x/runs/i"})
    assert report_of(out(), (), this=elsewhere) == report_of(out(), ()) and "instruction.md" not in report_of(out(), ())


def test_the_report_lists_the_found_finding_with_its_link_escaped_and_leaves_the_unfound_one_out() -> None:
    text = report_of(out(clean=("GLOSSARY.md", "INBOX.md")), checked_two())
    assert "\n## `README.md`\n" in text and "- See [F]\\(../FINDINGS.md) for more.\n  - Property: **linked**\n" in text
    assert '  - Evidence, in `FINDINGS.md`: "[F]\\(../FINDINGS.md)"' in text
    assert "](" not in text and "not in the file" not in text
    assert text.endswith("\n## Files the model says are fine\n\n`GLOSSARY.md`, `INBOX.md`\n")


def test_the_report_marks_a_proposed_new_property_and_omits_the_clean_section_when_nothing_is_clean() -> None:
    c = findings.get_findings(out(finding(property="vague", new_property="vague")), TREE)
    text = report_of(out(finding()), c)
    assert "Property: **vague** (proposed new)" in text and "Files the model says are fine" not in text
    assert report_of(out(), (), 0, 0.0).startswith("# Audit\n")


def test_a_quotation_and_a_sentence_with_a_line_break_are_shown_as_checked_on_one_line() -> None:
    c = findings.get_findings(out(finding(sentence="It is\n  wrong.", quote="See  the\nfigure 85%")), TREE)
    text = report_of(out(), c)
    assert "- It is wrong.\n  - Property" in text and '  - Evidence, in `README.md`: "See the figure 85%"\n' in text


def test_a_report_with_no_finding_kept_and_no_clean_file_says_so_in_one_sentence() -> None:
    text = report_of(out(), ())
    assert text.endswith("its history. This file is written by a script from the model's answer, which is kept in the run's record.\n\nNo finding was kept and no file was named as fine.\n")
    assert "No finding was kept" not in report_of(out(clean=("GLOSSARY.md",)), ())


# ---- message --------------------------------------------------------------------------------------------------------

def test_the_message_has_the_audit_type_the_counts_and_one_trail_line_per_found_finding() -> None:
    c = (*checked_two(), *findings.get_findings(out(finding(property="fair"), finding(property="vague", new_property="vague")), TREE))
    text = commit.to_text(report.commit_message(c))
    assert text.splitlines()[0] == "audit: 3 findings, 1 left out, against TRAIL.md"
    assert text.endswith("\n\nTrail: fair\nTrail: linked\nNew: vague\n") and not isinstance(commit.from_text(text), commit.Rejected)


def test_the_trail_of_the_message_is_each_property_once_in_order() -> None:
    c = findings.get_findings(out(finding(property="linked"), finding(property="fair"), finding(property="linked")), TREE)
    assert commit.to_text(report.commit_message(c)).endswith("\n\nTrail: fair\nTrail: linked\n")


def test_the_number_left_out_is_one_function() -> None:
    c = checked_two()
    assert report.left_out_of(c) == 1 and report.left_out_of(()) == 0


def test_kept_of_is_a_tuple() -> None:
    assert isinstance(report.kept_of(checked_two()), tuple)


def test_the_message_with_no_findings_is_one_line() -> None:
    assert commit.to_text(report.commit_message(())) == "audit: 0 findings, 0 left out, against TRAIL.md\n"


# ---- run ------------------------------------------------------------------------------------------------------------

def test_an_answer_is_written_to_audit_md_and_returned_as_success_with_its_message(monkeypatch: pytest.MonkeyPatch) -> None:
    given = answer(out(finding(), finding(quote="not in the file"), clean=("GLOSSARY.md",)))
    stand_in(monkeypatch, given)
    asked = written_by(monkeypatch)
    result = audit.run(THIS)
    checked = findings.get_findings(given.value, TREE)
    assert result == execution.Succeeded(message=report.commit_message(checked)) and list(asked) == ["AUDIT.md"]
    text = asked["AUDIT.md"]
    assert "Run 20 Dec 2026, 09:05 ET on commit `abc1234` by one fresh copy of `sonnet` with read-only tools" in text
    assert "Turns: 7. Cost: $0.1235. Findings: 1 whose quotation was found in the file named, 1 left out because it was not." in text


def test_a_call_that_reports_no_turns_or_cost_is_reported_as_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    stand_in(monkeypatch, answer(turns=None, cost=None))
    asked = written_by(monkeypatch)
    assert isinstance(audit.run(THIS), execution.Succeeded) and "Turns: unknown. Cost: unknown." in asked["AUDIT.md"]


def test_a_failure_of_the_call_is_a_failure_with_its_reason_and_writes_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    stand_in(monkeypatch, llm.Failed(reason="the call timed out after 1800 seconds", attempts=1, cost_usd=None))
    asked = written_by(monkeypatch)
    with pytest.raises(execution.Fault, match="the call timed out after 1800 seconds"):
        audit.run(THIS)
    assert asked == {}


def test_audit_reads_the_files_its_own_files_and_the_head_it_is_given_and_nothing_else(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = stand_in(monkeypatch, answer())
    asked = written_by(monkeypatch)
    result = audit.run(THIS.model_copy(update={"head": "fedcba9", "own_files": {"instruction.md": "Look.\n", report.TEMPLATE: THIS.own_files[report.TEMPLATE]}}))
    assert isinstance(result, execution.Succeeded) and "on commit `fedcba9`" in asked["AUDIT.md"]
    assert stub.call_args.args[0] == prompt_of("Look.\n", TRAIL_MD)


def test_the_model_may_read_the_files_with_the_turns_audit_has_always_used(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = stand_in(monkeypatch, answer())
    written_by(monkeypatch)
    audit.run(THIS)
    stub.assert_called_once()
    (prompt,), kw = stub.call_args
    assert {k: kw[k] for k in ("output", "model", "may_read_files", "max_turns")} == dict(output=AuditOutput, model="sonnet", may_read_files=True, max_turns=110)
    assert "attempts" not in kw      # the default of generate, two, is what audit has always used
    assert prompt == prompt_of(INSTRUCTION_MD, TRAIL_MD)


def test_the_prompt_is_character_for_character_what_the_legacy_step_built() -> None:
    from legacy import step as legacy_step
    from legacy.tree import FileText
    from legacy.shapes import wire_of
    instruction = INSTRUCTION_MD.strip()
    form = wire_of(AuditOutput, AuditOutput.example(), AuditOutput.model_json_schema).shown()
    old = legacy_step.build_input(instruction, form, (FileText(path="TRAIL.md", text=TRAIL_MD + "\n"),), "")
    assert prompt_of(INSTRUCTION_MD, TRAIL_MD + "\n") == old


def test_the_check_handed_to_generate_is_reason_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = stand_in(monkeypatch, answer())
    written_by(monkeypatch)
    audit.run(THIS)
    check = stub.call_args.kwargs["check"]
    bad = AuditOutput(findings=(finding(file="NO-SUCH.md"),), clean=())
    assert check(bad) == findings.reason_refused(bad, TREE) and check(bad) is not None
    assert check(out(finding())) is None


def test_the_instruction_that_ships_with_the_audit_has_its_questions() -> None:
    """An empty instruction file once passed every test: the prompt was built from whatever the file held."""
    import pathlib
    text = (pathlib.Path(__file__).resolve().parents[2] / "ops" / "audit" / "instruction.md").read_text(encoding="utf-8")
    assert len(text.split()) > 100 and text.count("?") >= 6, "ops/audit/instruction.md is empty or has lost its questions"

