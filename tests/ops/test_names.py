import pathlib
from datetime import datetime
from typing import Any
from unittest.mock import create_autospec
from zoneinfo import ZoneInfo

import pytest

from core import _llm, commit, execution, files, llm, template
from ops.names import ask, findings, report, run as names
from ops.names.findings import CheckedFinding, Finding, NamesOutput

ROOT = pathlib.Path(__file__).resolve().parents[2]
INSTRUCTION_MD = (ROOT / "ops" / "names" / ask.INSTRUCTION).read_text()
TREE = {"core/a.py": "def flush():\n    pass\n\nstore.flush(\n    1)\n", "core/b.py": "x = 1\n", "core/notes.md": "flush", "core/sub/c.py": "flush", "other/d.py": "flush", "README.md": "flush"}
STARTED = datetime(2026, 12, 21, 9, 5, 59, tzinfo=ZoneInfo("America/New_York"))
THIS = execution.Execution(id="i", name="names", root="/nowhere", folder="ops/names/runs/i", files=TREE, head="abc1234", started=STARTED, request="core\n",
                           own_files={ask.INSTRUCTION: INSTRUCTION_MD, report.TEMPLATE: (ROOT / "ops" / "names" / report.TEMPLATE).read_text()})


def finding(**kw: object) -> Finding:
    base: dict[str, object] = dict(file="core/a.py", name="flush", taken_for="It writes to disk; it empties a buffer.", better="clear", quote="store.flush( 1)")
    return Finding(**{**base, **kw})  # type: ignore[arg-type]


def out(*fs: Finding) -> NamesOutput:
    return NamesOutput(findings=fs)


def answer(value: NamesOutput | None = None, turns: int | None = 7, cost: float | None = 0.12345) -> _llm.Answer[NamesOutput]:
    return _llm.Answer(value=value or out(), attempts=1, cost_usd=cost, turns=turns, models=("m",))


def report_of(checked: tuple[CheckedFinding, ...], turns: int | None = 1, cost: float | None = 0.5, folder: str = "core", this: execution.Execution = THIS) -> str:
    return template.render(this.own_files[report.TEMPLATE], report.report_data(folder, checked, answer(turns=turns, cost=cost), this))


def stand_in(monkeypatch: pytest.MonkeyPatch, generated: object) -> Any:
    stub = create_autospec(llm.generate, return_value=generated)
    monkeypatch.setattr(llm, "generate", stub)
    return stub


def written_by(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """core's write replaced by a record of what was asked: path to text."""
    asked: dict[str, str] = {}
    monkeypatch.setattr(files, "write", lambda path, text: asked.update({path: text}))
    return asked


# ---- which files ----------------------------------------------------------------------------------------------------

def test_the_python_files_of_a_folder_are_those_directly_in_it() -> None:
    assert findings.python_files_of("core", TREE) == ("core/a.py", "core/b.py")
    assert findings.python_files_of("core/sub", TREE) == ("core/sub/c.py",)
    assert findings.python_files_of("none", TREE) == () and findings.python_files_of(".", TREE) == ()


# ---- reason_refused -------------------------------------------------------------------------------------------------

def test_findings_in_the_folder_with_names_that_occur_are_accepted() -> None:
    assert findings.reason_refused(out(finding(), finding(file="core/b.py", name="x")), "core", TREE) is None
    assert findings.reason_refused(out(), "core", TREE) is None
    assert findings.reason_refused(out(finding(file="core/../core/a.py")), "core", TREE) is None


@pytest.mark.parametrize("path", ["other/d.py", "core/notes.md", "core/sub/c.py", "core/none.py", "../core/a.py", "/core/a.py", "README.md"])
def test_a_file_outside_the_folder_or_not_python_refuses_the_whole_output(path: str) -> None:
    why = findings.reason_refused(out(finding(), finding(file=path)), "core", TREE)
    assert why is not None and repr(path) in why and "not a Python file of 'core'" in why


def test_a_name_that_does_not_occur_in_its_file_refuses_the_output() -> None:
    why = findings.reason_refused(out(finding(file="core/b.py", name="flush")), "core", TREE)
    assert why is not None and "name 'flush' does not occur in 'core/b.py'" in why


def test_the_first_reason_found_is_the_one_given() -> None:
    why = findings.reason_refused(out(finding(name="nowhere"), finding(file="other/d.py")), "core", TREE)
    assert why is not None and "'nowhere'" in why


# ---- the quotation --------------------------------------------------------------------------------------------------

def test_a_quotation_is_found_whatever_its_whitespace_and_missed_when_it_is_not_in_the_file() -> None:
    got = findings.get_findings(out(finding(), finding(quote="store.flush(1)"), finding(quote="words in no file"), finding(file="core/none.py"), finding(file="../core/a.py")), TREE)
    assert [f.quote_found for f in got] == [True, False, False, False, False]
    assert all(isinstance(f, CheckedFinding) for f in got) and got[0].better == "clear"
    assert findings.get_findings(out(finding(quote="store.flush(\n 1)")), TREE)[0].quote_found


def test_a_quotation_is_looked_for_in_the_file_the_finding_names() -> None:
    assert not findings.get_findings(out(finding(file="core/b.py", name="x", quote="store.flush( 1)")), TREE)[0].quote_found


# ---- the report -----------------------------------------------------------------------------------------------------

def checked_two() -> tuple[CheckedFinding, ...]:
    return findings.get_findings(out(finding(taken_for="See [F](../F.md) for more.", quote="store.flush("), finding(quote="not in the file")), TREE)


def test_the_report_opens_by_saying_what_was_read_and_found_and_does_not_claim_verification() -> None:
    text = report_of(checked_two(), 51, 0.6189)
    assert text.startswith("# Names\n\nRun 21 Dec 2026, 09:05 ET on commit `abc1234` by one fresh copy of `sonnet` with read-only tools, "
                           "from its own instruction file, on the Python files of `core`. Turns: 51. Cost: $0.6189. "
                           "Findings: 1 whose quotation was found in the file named, 1 left out because it was not.\n\n"
                           "Each run replaces this file; earlier runs are in its history. This file is written by a script from the model's answer, which is kept in the run's record.\n")
    assert "verified" not in text.lower()


def test_the_report_prints_the_cost_to_four_places_and_says_unknown_never_zero_for_none() -> None:
    assert "Cost: $0.1235." in report_of((), 7, 0.12345) and "Cost: $2.0000." in report_of((), 7, 2)
    assert "Turns: unknown. Cost: unknown. Findings:" in report_of((), None, None)
    assert "Turns: unknown. Cost: $0.0000." in report_of((), None, 0.0)      # a known zero is still a number


def test_the_report_does_not_know_where_the_instruction_file_is() -> None:
    elsewhere = THIS.model_copy(update={"folder": "operations/x/runs/i"})
    assert report_of((), this=elsewhere) == report_of(()) and "instruction.md" not in report_of(())


def test_the_report_lists_the_found_finding_by_file_with_its_link_escaped_and_leaves_the_unfound_one_out() -> None:
    text = report_of(checked_two())
    assert "\n## `core/a.py`\n\n- `flush`: See [F]\\(../F.md) for more.\n  - Better: `clear`\n  - Used in: \"store.flush(\"\n" in text
    assert "](" not in text and "not in the file" not in text and "No finding was kept" not in text


def test_findings_of_two_files_are_two_sections_in_order_of_first_appearance() -> None:
    got = findings.get_findings(out(finding(file="core/b.py", name="x", quote="x = 1"), finding(), finding(file="core/b.py", name="x", quote="x")), TREE)
    text = report_of(got)
    assert text.index("## `core/b.py`") < text.index("## `core/a.py`") and text.count("## `core/b.py`") == 1


def test_a_quotation_and_a_sentence_with_a_line_break_are_shown_as_checked_on_one_line() -> None:
    text = report_of(findings.get_findings(out(finding(taken_for="It is\n  wrong.", quote="store.flush(\n    1)")), TREE))
    assert "- `flush`: It is wrong.\n" in text and '  - Used in: "store.flush( 1)"\n' in text


def test_a_report_with_no_finding_kept_says_so_in_one_sentence() -> None:
    assert report_of(()).endswith("which is kept in the run's record.\n\nNo finding was kept.\n")


# ---- the message ----------------------------------------------------------------------------------------------------

def test_the_message_says_how_many_were_kept_and_how_many_left_out_and_passes_the_rules_of_a_message() -> None:
    text = commit.to_text(report.commit_message("core", checked_two()))
    assert text == "chore(names): 1 names kept, 1 left out, in core\n" and not isinstance(commit.from_text(text), commit.Rejected)
    assert commit.to_text(report.commit_message("ops/audit", ())) == "chore(names): 0 names kept, 0 left out, in ops/audit\n"


def test_the_number_left_out_and_the_kept_findings() -> None:
    c = checked_two()
    assert report.left_out_of(c) == 1 and report.left_out_of(()) == 0
    assert isinstance(report.kept_of(c), tuple) and len(report.kept_of(c)) == 1


# ---- run ------------------------------------------------------------------------------------------------------------

def test_an_answer_is_written_to_names_md_and_returned_as_success_with_its_message(monkeypatch: pytest.MonkeyPatch) -> None:
    given = answer(out(finding(), finding(quote="not in the file")))
    stand_in(monkeypatch, given)
    asked = written_by(monkeypatch)
    result = names.run(THIS)
    assert result == execution.Succeeded(message=report.commit_message("core", findings.get_findings(given.value, TREE))) and list(asked) == ["NAMES.md"]
    assert "on the Python files of `core`. Turns: 7. Cost: $0.1235. Findings: 1 whose quotation was found" in asked["NAMES.md"]


def test_the_folder_is_read_from_the_request_however_it_is_written(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = stand_in(monkeypatch, answer())
    written_by(monkeypatch)
    names.run(THIS.model_copy(update={"request": "  core/sub/../\n"}))
    assert "## The Python files of core\n\n- core/a.py\n- core/b.py" in stub.call_args.args[0]


@pytest.mark.parametrize("request_text", ["", "none", "core/notes.md", "..", "/core", "."])
def test_a_request_that_names_no_folder_with_python_files_is_a_fault_and_asks_nothing(monkeypatch: pytest.MonkeyPatch, request_text: str) -> None:
    stub = stand_in(monkeypatch, answer())
    asked = written_by(monkeypatch)
    with pytest.raises(execution.Fault, match="holds no Python file"):
        names.run(THIS.model_copy(update={"request": request_text}))
    stub.assert_not_called()
    assert asked == {}


def test_a_failure_of_the_call_is_a_fault_with_its_reason_and_writes_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    stand_in(monkeypatch, llm.Failed(reason="the call timed out after 1800 seconds", attempts=1, cost_usd=None))
    asked = written_by(monkeypatch)
    with pytest.raises(execution.Fault, match="the call timed out after 1800 seconds"):
        names.run(THIS)
    assert asked == {}


def test_a_call_that_reports_no_turns_or_cost_is_reported_as_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    stand_in(monkeypatch, answer(turns=None, cost=None))
    asked = written_by(monkeypatch)
    assert isinstance(names.run(THIS), execution.Succeeded) and "Turns: unknown. Cost: unknown." in asked["NAMES.md"]


def test_the_model_reads_with_sonnet_and_sixty_turns_from_the_instruction_the_form_and_the_files(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = stand_in(monkeypatch, answer())
    written_by(monkeypatch)
    names.run(THIS.model_copy(update={"head": "fedcba9", "own_files": {**THIS.own_files, ask.INSTRUCTION: "Look.\n"}}))
    (prompt,), kw = stub.call_args
    assert {k: kw[k] for k in ("output", "model", "may_read_files", "max_turns")} == dict(output=NamesOutput, model="sonnet", may_read_files=True, max_turns=60)
    assert prompt == "\n\n".join(["Look.", llm.describe(NamesOutput, NamesOutput.example()), "## The Python files of core\n\n- core/a.py\n- core/b.py"])


def test_the_check_handed_to_generate_is_reason_refused_for_the_folder(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = stand_in(monkeypatch, answer())
    written_by(monkeypatch)
    names.run(THIS)
    check = stub.call_args.kwargs["check"]
    bad = out(finding(file="other/d.py"))
    assert check(bad) == findings.reason_refused(bad, "core", TREE) and check(bad) is not None
    assert check(out(finding())) is None


def test_the_example_reply_is_itself_a_valid_shape_and_the_instruction_names_every_field() -> None:
    assert NamesOutput.model_validate(NamesOutput.example().model_dump()) == NamesOutput.example()
    assert all(f"- {field}:" in INSTRUCTION_MD for field in Finding.model_fields) and len(INSTRUCTION_MD.split()) > 80
