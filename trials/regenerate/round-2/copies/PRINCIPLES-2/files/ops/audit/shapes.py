"""Pure: the shapes of the audit: the model's reply, and what the report's template is given."""
from base.shape import Shape, Text


class Finding(Shape):
    file: Text
    property: Text
    sentence: Text
    quote: Text
    quote_file: Text
    new_property: Text | None = None      # the same word as `property` when the finding proposes a property that TRAIL.md does not have


class Reply(Shape):
    findings: tuple[Finding, ...]
    clean: tuple[Text, ...]      # the files in scope that were checked and found fine


class Audit(Shape):
    """The model's accepted reply and what the call cost."""
    reply: Reply
    turns: int | None
    cost_usd: float | None
    models: tuple[str, ...]


class Claim(Shape):
    """A reply set against what exists: the files of the repository and the properties of TRAIL.md."""
    reply: Reply
    files: frozenset[str]
    properties: frozenset[str]


class Line(Shape):
    sentence: str
    property: str
    proposed: bool
    quote_file: str
    quote: str


class Group(Shape):
    file: str
    findings: tuple[Line, ...]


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
