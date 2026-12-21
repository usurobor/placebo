"""The shapes of the audit: what the model answers, and what the report shows."""
from core.shape import Shape, Text


class Finding(Shape):
    """One problem the model demonstrates. `new_property` is set, equal to `property`, when no property of TRAIL.md fits."""
    file: Text      # the text that needs correction, from the repository root
    property: Text      # the exact label of a row of TRAIL.md, or the proposed new word
    new_property: Text | None = None
    sentence: Text      # what the text says and what the evidence shows instead
    quote_file: Text      # the file the quotation is copied from
    quote: Text


class Reply(Shape):
    """The whole answer of the model."""
    findings: tuple[Finding, ...]
    clean: tuple[Text, ...]      # the files in scope that were checked and found fine


class Audited(Shape):
    """The accepted reply with what the call cost."""
    reply: Reply
    models: tuple[str, ...]
    turns: int | None
    cost_usd: float | None


class ShownFinding(Shape):
    sentence: str
    property: str
    proposed: bool
    quote_file: str
    quote: str


class Group(Shape):
    file: str
    findings: tuple[ShownFinding, ...]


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
