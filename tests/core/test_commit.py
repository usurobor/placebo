import pytest

from core import _commit as commit
from core._commit import Commit
from core._rules import Rejected


def test_a_first_line_that_is_not_a_header_has_no_typed_value() -> None:
    assert commit.build(commit.read("just some words")) == "line 1: no type(scope): subject"


def test_a_type_outside_the_list_is_refused_naming_the_types() -> None:
    why = commit.build(commit.read("bogus: do a thing"))
    assert isinstance(why, str) and "the type is one of feat, fix" in why


def test_parse_of_a_message_that_breaks_a_rule_is_rejected_with_the_rule_and_the_line() -> None:
    result = commit.parse("feat: " + "x" * 80)
    assert isinstance(result, Rejected) and "first_line_fits" in result.reason and "line 1" in result.reason


def test_parse_of_a_good_message_gives_the_typed_commit() -> None:
    assert commit.parse("fix(audit): say it once\n\nwhy\n\nTrail: linked\n") == Commit(type="fix", scope="audit", subject="say it once", body="why", trail=("linked",))


def test_render_of_a_commit_that_breaks_a_rule_raises_and_names_the_rule() -> None:
    with pytest.raises(ValueError, match="breaks the schema.*first_line_fits"):
        commit.render(Commit(type="feat", subject="x" * 80))
