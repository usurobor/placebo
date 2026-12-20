import json
from datetime import datetime, timezone
from typing import Annotated, Literal

import pytest

from base.shape import Aware, Field, Invalid, Json, ReadOnlyTexts, Shape, Text, matches, reader


class Point(Shape):
    x: int
    label: Text = "a"


def test_a_shape_is_frozen() -> None:
    p = Point(x=1)
    with pytest.raises(Invalid):
        p.x = 2  # type: ignore[misc]


def test_a_shape_is_strict_and_refuses_a_field_it_does_not_name() -> None:
    with pytest.raises(Invalid):
        Point(x="1")  # type: ignore[arg-type]
    with pytest.raises(Invalid):
        Point(x=1, y=2)  # type: ignore[call-arg]


def test_a_text_may_not_be_empty() -> None:
    with pytest.raises(Invalid):
        Point(x=1, label="")


class Pattern(Shape):
    word: Annotated[str, matches(r"^[a-z]+$")]


def test_a_text_that_does_not_fit_the_pattern_is_refused() -> None:
    assert Pattern(word="ab").word == "ab"
    with pytest.raises(Invalid):
        Pattern(word="a b")


class Moment(Shape):
    at: Aware
    files: ReadOnlyTexts
    value: Json = None


def test_a_datetime_must_carry_its_time_zone_and_texts_are_a_copy_nobody_can_write_to() -> None:
    source = {"a": "1"}
    m = Moment(at=datetime(2026, 1, 1, tzinfo=timezone.utc), files=source)
    source["b"] = "2"
    assert dict(m.files) == {"a": "1"}
    with pytest.raises(TypeError):
        m.files["c"] = "3"  # type: ignore[index]
    with pytest.raises(Invalid):
        Moment(at=datetime(2026, 1, 1), files={})


class A(Shape):
    kind: Literal["a"] = "a"


class B(Shape):
    kind: Literal["b"] = "b"
    n: int = Field(default_factory=lambda: 3)


def test_a_json_text_is_read_as_the_class_its_tag_names_and_a_bad_one_is_invalid() -> None:
    read = reader(Annotated[A | B, Field(discriminator="kind")])
    assert read.validate_json(json.dumps({"kind": "b"})) == B(n=3)
    with pytest.raises(Invalid):
        read.validate_json("{")
