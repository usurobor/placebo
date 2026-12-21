"""Pure: pydantic under the names the layers above use: the one frozen, strict shape, a text that may not be empty, and the few things a shape's fields and reading need."""
from collections.abc import Mapping
from types import MappingProxyType
from typing import Annotated, Any

from pydantic import AfterValidator, AwareDatetime, BaseModel, ConfigDict, Field as Field, JsonValue, StringConstraints, TypeAdapter, ValidationError


class Shape(BaseModel):
    """Frozen, strict, and refusing a field it does not name."""
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)


class Tolerant(Shape):
    """A shape for what a program we do not own prints: it reads the fields it names and ignores the rest."""
    model_config = ConfigDict(extra="ignore")


Text = Annotated[str, StringConstraints(min_length=1)]
Aware = AwareDatetime      # a date and time with its time zone
Json = JsonValue      # any value JSON can hold
Invalid = ValidationError      # what reading a value as a shape raises when it does not fit


def matches(pattern: str) -> Any:
    """For `Annotated[str, matches(r"^a+$")]`: a text that fits the pattern from its first character."""
    return StringConstraints(pattern=pattern)


def _read_only(texts: Mapping[str, str]) -> Mapping[str, str]:
    return MappingProxyType(dict(texts))


ReadOnlyTexts = Annotated[Mapping[str, str], AfterValidator(_read_only)]      # a private copy, that cannot be written to


# `Field` (kept under its own name, which the type checker's pydantic plugin looks for) gives a field its default factory, or the tag that tells the classes of a union apart.


def reader(kind: Any) -> TypeAdapter[Any]:
    """Reads a JSON text as `kind`, a shape or a union of shapes: `reader(kind).validate_json(text)` returns the value or raises `Invalid`."""
    return TypeAdapter(kind)
