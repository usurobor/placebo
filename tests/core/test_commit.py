import pytest

from core import _commit as commit
from core._commit import Commit
from core._rules import Rejected


def test_a_first_line_that_is_not_a_header_has_no_typed_value() -> None:
    assert commit.build(commit.read("just some words")) == "line 1: no type(scope): subject"


def test_a_type_outside_the_list_is_refused_naming_the_types() -> None:
    why = commit.build(commit.read("bogus: do a thing"))
    assert isinstance(why, str) and "the type is one of feat, fix" in why


def test_from_text_of_a_message_that_breaks_a_rule_is_rejected_with_the_rule_and_the_line() -> None:
    result = commit.from_text("feat: " + "x" * 80)
    assert isinstance(result, Rejected) and "first_line_fits" in result.reason and "line 1" in result.reason


def test_from_text_of_a_good_message_gives_the_typed_commit() -> None:
    assert commit.from_text("fix(audit): say it once\n\nwhy\n\nTrail: linked\n") == Commit(type="fix", scope="audit", subject="say it once", body="why", trail=("linked",))


def test_to_text_of_a_commit_that_breaks_a_rule_raises_and_names_the_rule() -> None:
    with pytest.raises(ValueError, match="breaks the schema.*first_line_fits"):
        commit.to_text(Commit(type="feat", subject="x" * 80))


def test_the_rejections_of_a_message_are_the_nine_rules_in_order_then_those_the_caller_adds() -> None:
    def always(m: commit.Message) -> str | None:
        return "a repository rule"
    found = commit.rejections_of_message("wip: x [skip ci]", also=(always,))
    assert [r.rule for r in found] == ["skip_marker", "fits_the_types", "always"]
    assert commit.rejections_of_message("feat: a thing") == ()
    assert commit.why_not_a_message(Commit(type="feat", subject="x" * 80)).startswith("first_line_fits: ") and commit.why_not_a_message(Commit(type="feat", subject="a thing")) == ""


def test_a_new_trailer_lands_in_new_and_a_trail_trailer_in_trail_and_the_key_is_matched_by_its_exact_case() -> None:
    built = commit.build(commit.read("feat: a thing\n\nwhy\n\nTrail: linked\nNew: sharp\nNew: plain"))
    assert built == Commit(type="feat", subject="a thing", body="why", trail=("linked",), new=("sharp", "plain"))
    other_case = commit.build(commit.read("feat: a thing\n\nwhy\n\nnew: a\nNEW: b\nNew: c"))
    assert isinstance(other_case, Commit) and other_case.new == ("c",)
    assert commit.trailer_key_is_allowed(commit.read("feat: a thing\n\nwhy\n\nnew: a")) == "line 5: trailer key 'new' is not one of ('Trail', 'New')"

def test_the_trailer_block_is_the_last_paragraph_when_every_line_of_it_is_a_trailer() -> None:
    m = commit.read("feat: a thing\n\nwhy\n\nTrail: linked\nNew: sharp")
    assert (m.start, m.trailers) == (4, ((5, "Trail", "linked"), (6, "New", "sharp")))
    assert commit.read("feat: a thing\n\nwhy\nTrail: linked").trailers == ()      # no blank line before it: part of the body
    assert commit.read("feat: a thing\n\nwhy\n\nTrail: linked\nnot a trailer").trailers == ()      # one line of the paragraph is not a trailer
    assert commit.read("feat: a thing\n\nTrail: linked\n\nlast paragraph").trailers == ()      # a trailer that is not in the last paragraph
    assert commit.read("feat: a thing\n\nwhy").trailers == ()


def test_a_subject_that_is_a_banned_word_is_refused_whatever_its_case_and_a_longer_subject_is_not() -> None:
    for subject in ("wip", "Update", "MISC"):
        assert commit.subject_is_not_a_banned_word(commit.read(f"chore: {subject}")) == f"line 1: {subject!r} says nothing; the subject says what changed"
    assert commit.subject_is_not_a_banned_word(commit.read("chore: update the lock file")) is None
    assert commit.subject_is_not_a_banned_word(commit.read("not a header")) is None


def test_a_first_line_of_exactly_72_characters_fits_and_73_does_not() -> None:
    assert commit.first_line_fits(commit.read("feat: " + "x" * 66)) is None
    assert commit.first_line_fits(commit.read("feat: " + "x" * 67)) == "line 1: the first line is 73 characters; at most 72"
