import pytest

from base.template import UndefinedName
from core import template
from core.shape import Shape


class Data(Shape):
    name: str
    items: tuple[str, ...] = ()


def test_a_template_places_the_fields_of_the_data_and_loops() -> None:
    assert template.render("Hello {{ name }}:\n{% for i in items %}\n- {{ i }}\n{% endfor %}\n", Data(name="Ann", items=("a", "b"))) == "Hello Ann:\n- a\n- b\n"


def test_a_name_the_data_lacks_is_an_error_and_never_an_empty_string() -> None:
    with pytest.raises(UndefinedName):
        template.render("Hello {{ nobody }}", Data(name="Ann"))
