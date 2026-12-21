"""The shapes of the audit: what the model replies, what was kept of it, and what the report shows."""
from core.shape import Shape, Text


class Finding(Shape):
    file: Text      # the text that needs correction
    property: Text      # a label of TRAIL.md, or the proposed new one
    sentence: Text
    quote: Text
    quote_file: Text
    new_property: Text | None = None      # set, and equal to `property`, when the finding proposes a property TRAIL.md lacks


class Reply(Shape):
    findings: tuple[Finding, ...]
    clean: tuple[Text, ...]      # the files that were in scope, checked, and found fine


class Asked(Shape):
    """The model's accepted reply, and what the call took."""
    reply: Reply
    models: tuple[str, ...]
    turns: int | None
    cost_usd: float | None


class Checked(Shape):
    """The findings whose quotation is in its file, and how many were not."""
    kept: tuple[Finding, ...]
    left_out: int


class ReportedFinding(Shape):
    sentence: str
    property: str
    proposed: bool
    quote_file: str
    quote: str


class FileFindings(Shape):
    file: str
    findings: tuple[ReportedFinding, ...]


class Report(Shape):
    when: str
    commit: str
    model: str
    turns: str
    cost: str
    kept: int
    left_out: int
    by_file: tuple[FileFindings, ...]
    clean: tuple[str, ...]
