"""Pure: a template and a data value in, text out."""
from base import template
from base.shape import Shape


def render(text: str, data: Shape) -> str:
    """The template `text` with the fields of `data` as its names. A name the template uses and the data lacks raises `base.template.UndefinedName`; the caller gives the text, and nothing is read from disk."""
    return template.render(text, dict(data))
