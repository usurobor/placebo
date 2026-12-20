import jinja2
import pytest

from core import template
from core.shape import Shape


class Data(Shape):
    name: str
    items: tuple[str, ...] = ()


def test_a_template_places_the_fields_of_the_data_and_loops() -> None:
    assert template.render("Hello {{ name }}:\n{% for i in items %}\n- {{ i }}\n{% endfor %}\n", Data(name="Ann", items=("a", "b"))) == "Hello Ann:\n- a\n- b\n"


def test_a_name_the_data_lacks_is_an_error_and_never_an_empty_string() -> None:
    with pytest.raises(jinja2.UndefinedError):
        template.render("Hello {{ nobody }}", Data(name="Ann"))
    with pytest.raises(jinja2.UndefinedError):
        template.render("{{ ' (new)' if name.missing else '' }}", Data(name="Ann"))


def test_the_output_is_markdown_and_nothing_is_escaped() -> None:
    assert template.render("{{ name }}", Data(name="<b>&\"x\"</b> [a](b)")) == "<b>&\"x\"</b> [a](b)"


def test_a_line_that_holds_only_a_block_tag_leaves_no_blank_line_and_the_trailing_newline_is_kept() -> None:
    text = "start\n  {% if name %}\n  yes\n  {% endif %}\nend\n"
    assert template.render(text, Data(name="x")) == "start\n  yes\nend\n"
    assert template.render(text, Data(name="")) == "start\nend\n"
    assert template.render("no newline", Data(name="x")) == "no newline" and template.render("one\n\n", Data(name="x")) == "one\n\n"


def test_the_template_is_the_text_given_and_a_name_of_the_environment_is_not_the_data() -> None:
    assert template.render("{{ name }}{{ items | join(',') }}", Data(name="n", items=("a", "b"))) == "na,b"
