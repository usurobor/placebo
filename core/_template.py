"""Pure: a template and a data value in, text out. Jinja2 under settings that suit Markdown: a name the data lacks is an error, nothing is HTML-escaped, and a line holding only a block tag leaves no blank line, so a template reads as the text it makes."""
import jinja2

from core._shape import Shape

_ENVIRONMENT = jinja2.Environment(undefined=jinja2.StrictUndefined, autoescape=False, trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)


def render(text: str, data: Shape) -> str:
    """The template `text` with the fields of `data` as its names. A name the template uses and the data lacks raises `jinja2.UndefinedError`; the caller gives the text, and nothing is read from disk."""
    return _ENVIRONMENT.from_string(text).render(dict(data))
