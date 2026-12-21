"""Pure: Jinja2 under settings that suit Markdown: a name the data lacks is an error, nothing is HTML-escaped, and a line holding only a block tag leaves no blank line, so a template reads as the text it makes."""
from collections.abc import Mapping

import jinja2

UndefinedName = jinja2.UndefinedError      # what render raises for a name the template uses and the data lacks

_ENVIRONMENT = jinja2.Environment(undefined=jinja2.StrictUndefined, autoescape=False, trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)


def render(text: str, names: Mapping[str, object]) -> str:
    """The template `text` with `names` as its names; nothing is read from disk."""
    return _ENVIRONMENT.from_string(text).render(dict(names))
