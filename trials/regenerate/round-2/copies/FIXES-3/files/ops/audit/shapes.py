"""The shapes of the audit: what the model replies, what is learned of the call, what is kept, and what the report shows."""
from core.shape import Shape, Text


class Finding(Shape):
    """One problem the model reports, as it wrote it."""
    file: Text      # the text that needs correction, from the repository root
    property: Text      # the exact TRAIL.md label, or a new word when proposing
    new_property: Text | None = None      # the same new word as `property` when the finding proposes a property; else null
    sentence: Text      # what the file says and what the evidence shows instead
    quote_file: Text      # the file the quotation is copied from
    quote: Text      # an exact quotation from quote_file


class Reply(Shape):
    """What the model answers."""
    findings: tuple[Finding, ...]
    clean: tuple[Text, ...]      # files in scope that were checked and found fine


class Asked(Shape):
    """The reply, with what the call cost."""
    reply: Reply
    models: tuple[str, ...]
    turns: int | None
    cost_usd: float | None


class Judged(Shape):
    """The reply with every finding sorted by whether its quotation was found in its file."""
    asked: Asked
    kept: tuple[Finding, ...]
    left_out: int


class ShownFinding(Shape):
    sentence: str
    property: str
    proposed: bool
    quote_file: str
    quote: str


class FileGroup(Shape):
    file: str
    findings: tuple[ShownFinding, ...]


class Report(Shape):
    """The names of report.md.j2."""
    when: str
    commit: str
    model: str
    turns: str
    cost: str
    kept: int
    left_out: int
    by_file: tuple[FileGroup, ...]
    clean: tuple[str, ...]
