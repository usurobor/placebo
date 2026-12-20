"""Pure: the base of every shape here, and how a shape is shown to a model and read back.

A shape is a frozen pydantic class that refuses fields it does not name. A reply is read with `Wire.read`, which returns the typed value or the
reason in words; the text shown to the model is the class's JSON Schema and one valid example built from the class, so a shape is written once.
"""
import json
from dataclasses import dataclass
from typing import Annotated, Any, Callable, Generic, TypeVar, cast

from pydantic import BaseModel, JsonValue, ConfigDict, StringConstraints, TypeAdapter, ValidationError

T = TypeVar("T")
S = TypeVar("S", bound=BaseModel)


class Shape(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)


Text = Annotated[str, StringConstraints(min_length=1)]


def changed(shape: S, **fields: object) -> S:
    """A copy of a shape with some fields replaced."""
    return shape.model_copy(update=fields)      # pydantic's interface is a dictionary; the keywords become one here and nowhere else


def explain(e: ValidationError) -> str:
    """One line per problem: where it is in the value and what is wrong there."""
    lines = []
    for x in e.errors(include_url=False):      # a list of dictionaries: pydantic's own error report
        if x["type"] == "json_invalid":
            return f"the reply is not one JSON value: {x['msg']}"
        where = ".".join(str(p) for p in x["loc"]) or "(the whole reply)"
        got = "" if x["type"] in ("missing", "extra_forbidden") else f" (got {json.dumps(x['input'], ensure_ascii=False)[:80]})"
        lines.append(f"- `{where}`: {x['msg']}{got}")
    return "the reply does not fit the shape:\n" + "\n".join(lines[:30])


@dataclass(frozen=True)
class Wire(Generic[T]):
    """How a reply of one type is read from text and described to the model."""
    adapter: "TypeAdapter[T]"
    example: T | None
    schema: str
    raw: bool = False      # the reply is the text itself and the model is shown no shape

    def read(self, text: str) -> "tuple[T, None] | tuple[None, str]":
        if self.raw:
            return cast(T, text), None      # a raw wire's T is str
        try:
            return self.adapter.validate_json(text), None
        except ValidationError as e:
            return None, explain(e)

    def dump(self, value: T) -> JsonValue:
        out: JsonValue = json.loads(self.adapter.dump_json(value))
        return out

    def shown(self) -> str:
        """The shape and one valid value, as the model sees them."""
        if self.raw:
            return ""
        shape = f"JSON Schema of the reply:\n\n```json\n{self.schema}\n```"
        if self.example is None:
            return f"## Shape (JSON)\n\n{shape}"
        return f"## Shape and one valid example (JSON)\n\n{shape}\n\nOne valid reply:\n\n```json\n{self.adapter.dump_json(self.example, indent=1).decode()}\n```"


def wire_of(cls: object, example: T | None, schema: Callable[[], dict[str, Any]] | None = None) -> Wire[T]:
    # `schema` returns pydantic's JSON Schema, a dictionary: the library's own interface
    adapter: TypeAdapter[T] = TypeAdapter(cast(Any, cls))      # a class or a union of classes
    return Wire(adapter, example, json.dumps(schema() if schema else adapter.json_schema(), indent=1))
