"""Pure: the base of every shape here, and how a validation error is told in words.

A shape is a frozen pydantic class that refuses fields it does not name.
"""
import json
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints, ValidationError

__all__ = ["Shape", "Text", "explain"]

class Shape(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)


Text = Annotated[str, StringConstraints(min_length=1)]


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
