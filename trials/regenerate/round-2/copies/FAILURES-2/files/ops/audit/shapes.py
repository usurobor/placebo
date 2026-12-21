"""The shapes of the audit: what the model answers, and what the report shows."""
from core.shape import Shape, Text

REPORT = "AUDIT.md"


class Finding(Shape):
    file: Text            # the text that needs correction, from the repository root
    property: Text        # the exact TRAIL.md label, or the new word when none fits
    new_property: Text | None      # the same new word as `property` when none fits; null otherwise
    sentence: Text        # what the text says and what the evidence shows instead
    quote_file: Text      # the file the quotation is copied from
    quote: Text           # an exact quotation from quote_file


class Reply(Shape):
    findings: tuple[Finding, ...]
    clean: tuple[Text, ...]      # the files in scope that were checked and found fine


class Audited(Shape):
    """The model's accepted reply and what the call cost."""
    reply: Reply
    turns: int | None
    cost_usd: float | None
    models: tuple[str, ...]


class ReportedFinding(Shape):
    sentence: str
    property: str
    proposed: bool
    quote_file: str
    quote: str


class FileGroup(Shape):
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
    by_file: tuple[FileGroup, ...]
    clean: tuple[str, ...]
