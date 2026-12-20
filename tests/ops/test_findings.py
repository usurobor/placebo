import pytest

from core import _commit as commit
from core.files import FileText, Files
from ops.audit import findings
from ops.audit.findings import AuditOutput, CheckedFinding, Finding

TRAIL = "| Property | Broken before |\n|---|---|\n| linked | a link led nowhere |\n| fair | a comparison was not |\n"
TREE = Files(tracked=(FileText(path="TRAIL.md", text=TRAIL), FileText(path="README.md", text="See  the\nfigure 85% of runs here.\n"), FileText(path="a/b.md", text="x")))


def finding(**kw: object) -> Finding:
    base: dict[str, object] = dict(file="README.md", property="linked", sentence="It is wrong.", quote="85% of runs", quote_file="README.md")
    return Finding(**{**base, **kw})  # type: ignore[arg-type]


def out(*fs: Finding, clean: tuple[str, ...] = ()) -> AuditOutput:
    return AuditOutput(findings=fs, clean=clean)


# ---- problem ----------------------------------------------------------------------------------------------------

def test_an_output_of_findings_that_name_real_files_and_known_properties_is_accepted() -> None:
    assert findings.problem(out(finding(), finding(file="a/b.md", property="fair")), TREE) is None
    assert findings.problem(out(), TREE) is None
    assert findings.problem(AuditOutput.example(), TREE) is None


@pytest.mark.parametrize("path", ["NO-SUCH.md", "../README.md", "/README.md", "a/../../README.md"])
def test_a_file_that_is_not_in_the_repository_refuses_the_whole_output(path: str) -> None:
    why = findings.problem(out(finding(), finding(file=path)), TREE)
    assert why is not None and repr(path) in why and "not a file of the repository" in why


def test_a_property_that_is_not_a_row_and_not_declared_refuses_the_output() -> None:
    why = findings.problem(out(finding(property="vague")), TREE)
    assert why is not None and "'vague' is not a row of TRAIL.md and is not declared in new_property" in why


def test_a_new_property_must_equal_the_property_and_not_be_a_row() -> None:
    assert findings.problem(out(finding(property="vague", new_property="vague")), TREE) is None
    differs = findings.problem(out(finding(property="vague", new_property="other")), TREE)
    assert differs is not None and "must equal property 'vague'" in differs
    row = findings.problem(out(finding(property="linked", new_property="linked")), TREE)
    assert row is not None and "not be a row of TRAIL.md" in row


def test_the_first_reason_found_is_the_one_given() -> None:
    why = findings.problem(out(finding(property="vague"), finding(file="NO-SUCH.md")), TREE)
    assert why is not None and "'vague'" in why


# ---- marked -----------------------------------------------------------------------------------------------------

def test_marked_finds_a_quotation_whatever_its_whitespace_and_misses_one_that_is_not_in_the_file() -> None:
    got = findings.marked(out(finding(quote="See the figure 85%"), finding(quote="words in no file"), finding(quote="x", quote_file="a/b.md"),
                              finding(quote="x", quote_file="NO-SUCH.md"), finding(quote="x", quote_file="../README.md"), finding(quote="x", quote_file="/a/b.md")), TREE)
    assert [f.found for f in got] == [True, False, True, False, False, False]
    assert all(isinstance(f, CheckedFinding) for f in got) and got[0].sentence == "It is wrong."


def test_marked_looks_in_the_file_the_quotation_names_and_not_the_file_of_the_finding() -> None:
    assert findings.marked(out(finding(file="a/b.md", quote="85% of runs", quote_file="README.md")), TREE)[0].found


# ---- report -----------------------------------------------------------------------------------------------------

def checked_two() -> tuple[CheckedFinding, ...]:
    link = "See [F](../FINDINGS.md) for more."
    return findings.marked(out(finding(sentence=link, quote="[F](../FINDINGS.md)", quote_file="FINDINGS.md"), finding(quote="not in the file")),
                           Files(tracked=(*TREE.tracked, FileText(path="FINDINGS.md", text="a [F](../FINDINGS.md) b"))))


def test_the_report_opens_by_saying_what_was_found_and_does_not_claim_verification() -> None:
    text = findings.report(out(clean=("GLOSSARY.md", "INBOX.md")), checked_two(), "20 Dec 2026, 09:00 ET", "abc1234", "sonnet", 51, 0.6189).text
    assert text.startswith("# Audit\n\nRun 20 Dec 2026, 09:00 ET on commit `abc1234` by one fresh copy of `sonnet` with read-only tools, "
                           "from the instructions in `ops/audit/instruction.md`. Turns: 51. Cost: $0.6189. "
                           "Findings: 1 whose quotation was found in the file named, 1 left out because it was not.\n\n"
                           "Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.\n")
    assert "verified" not in text.lower()


def test_the_report_says_unknown_for_a_turn_count_or_a_cost_that_is_none_and_never_zero() -> None:
    head = findings.report(out(), (), "w", "c", "m", None, None).text.splitlines()[2]
    assert "Turns: unknown. Cost: unknown. Findings:" in head and "$" not in head
    assert "Turns: 4. Cost: unknown." in findings.report(out(), (), "w", "c", "m", 4, None).text
    assert "Turns: unknown. Cost: $0.0." in findings.report(out(), (), "w", "c", "m", None, 0.0).text      # a known zero is still written as a number


def test_the_report_lists_the_found_finding_with_its_link_escaped_and_leaves_the_unfound_one_out() -> None:
    text = findings.report(out(clean=("GLOSSARY.md", "INBOX.md")), checked_two(), "w", "c", "m", 1, 0.5).text
    assert "\n## `README.md`\n" in text and "- See [F]\\(../FINDINGS.md) for more.\n  - Property: **linked**\n" in text
    assert '  - Evidence, in `FINDINGS.md`: "[F]\\(../FINDINGS.md)"' in text
    assert "](" not in text and "not in the file" not in text
    assert text.endswith("\n## Nothing wrong\n\n`GLOSSARY.md`, `INBOX.md`\n")


def test_the_report_marks_a_proposed_new_property_and_omits_the_clean_section_when_nothing_is_clean() -> None:
    c = findings.marked(out(finding(property="vague", new_property="vague")), TREE)
    text = findings.report(out(finding()), c, "w", "c", "m", 1, 0.5).text
    assert "Property: **vague** (proposed new)" in text and "Nothing wrong" not in text
    assert findings.report(out(), (), "w", "c", "m", 0, 0.0).path == "AUDIT.md"


# ---- message ----------------------------------------------------------------------------------------------------

def test_the_message_has_the_audit_type_the_counts_and_one_trail_line_per_found_finding() -> None:
    c = (*checked_two(), *findings.marked(out(finding(property="fair"), finding(property="vague", new_property="vague")), TREE))
    text = commit.render(findings.message(c))
    assert text.splitlines()[0] == "audit: 3 findings, 1 left out, against TRAIL.md"
    assert text.endswith("\n\nTrail: linked\nTrail: fair\nNew: vague\n") and not isinstance(commit.parse(text), commit.Rejected)


def test_the_message_with_no_findings_is_one_line() -> None:
    assert commit.render(findings.message(())) == "audit: 0 findings, 0 left out, against TRAIL.md\n"
