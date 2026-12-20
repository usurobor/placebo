import pytest

from base.template import UndefinedName, render


def test_a_template_places_its_names_and_loops() -> None:
    assert render("Hello {{ name }}:\n{% for i in items %}\n- {{ i }}\n{% endfor %}\n", {"name": "Ann", "items": ("a", "b")}) == "Hello Ann:\n- a\n- b\n"


def test_a_name_the_data_lacks_is_an_error_and_never_an_empty_string() -> None:
    with pytest.raises(UndefinedName):
        render("Hello {{ nobody }}", {"name": "Ann"})
    with pytest.raises(UndefinedName):
        render("{{ ' (new)' if name.missing else '' }}", {"name": "Ann"})


def test_the_output_is_markdown_and_nothing_is_escaped() -> None:
    assert render("{{ name }}", {"name": "<b>&\"x\"</b> [a](b)"}) == "<b>&\"x\"</b> [a](b)"


def test_a_line_that_holds_only_a_block_tag_leaves_no_blank_line_and_the_trailing_newline_is_kept() -> None:
    text = "start\n  {% if name %}\n  yes\n  {% endif %}\nend\n"
    assert render(text, {"name": "x"}) == "start\n  yes\nend\n"
    assert render(text, {"name": ""}) == "start\nend\n"
    assert render("no newline", {}) == "no newline" and render("one\n\n", {}) == "one\n\n"


def test_the_template_is_the_text_given_and_a_name_of_the_environment_is_not_the_data() -> None:
    assert render("{{ name }}{{ items | join(',') }}", {"name": "n", "items": ("a", "b")}) == "na,b"
