"""Pure: the shapes of the audit: the model's reply, and the data the report is rendered from."""
from core.shape import Shape, Text


class Finding(Shape):
    file: Text      # the text that needs correction
    property: Text      # the exact TRAIL.md label, or the new word when none fits
    new_property: Text | None      # the same new word as `property` when none fits; null otherwise
    sentence: Text      # what the file says and what the evidence shows instead
    quote_file: Text      # the file the quotation is copied from
    quote: Text      # an exact quotation from quote_file


class Reply(Shape):
    findings: tuple[Finding, ...]
    clean: tuple[Text, ...]      # the files in scope that were checked and found fine


class Spent(Shape):
    """What the model's call took."""
    models: tuple[str, ...]
    turns: int | None
    cost_usd: float | None


class Shown(Shape):
    """A finding as the report shows it."""
    sentence: str
    property: str
    proposed: bool
    quote_file: str
    quote: str


class Group(Shape):
    file: str
    findings: tuple[Shown, ...]


class Report(Shape):
    when: str
    commit: str
    model: str
    turns: str
    cost: str
    kept: int
    left_out: int
    by_file: tuple[Group, ...]
    clean: tuple[str, ...]
